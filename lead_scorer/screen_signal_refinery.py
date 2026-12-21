"""Computer-Use screen-harvested multi-signal entity refinery, OS-14 redaction, and RFC 8785 JCS receipts."""
from __future__ import annotations

import hashlib
import hmac
import json
import math
import re
from typing import Any

from .scoring import load_scoring_grid, score_lead_record

_REDACTION_RULES = (
    (re.compile(r"\bsk-[A-Za-z0-9_-]+"), "[REDACTED_SECRET]"),
    (re.compile(r"\bgh[pousr]_[A-Za-z0-9_]+"), "[REDACTED_SECRET]"),
    (re.compile(r"\bAKIA[0-9A-Z]+"), "[REDACTED_SECRET]"),
    (re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._\-~+/]+=*"), "[REDACTED_SECRET]"),
    (re.compile(r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]+"), "[REDACTED_EMAIL]"),
)

_REACTION_RX = re.compile(r"\b(\d+)\s+(?:reactions?|likes?|upvotes?|stars?)\b", re.IGNORECASE)
_COMMENT_RX = re.compile(r"\b(\d+)\s+(?:comments?|replies)\b", re.IGNORECASE)
_SELF_REPLY_RX = re.compile(r"\b(\d+)\s+(?:author\s+replies|self\s+replies)\b", re.IGNORECASE)
_DAYS_AGO_RX = re.compile(r"\b(\d+)\s+days?\s+ago\b", re.IGNORECASE)
_HOURS_AGO_RX = re.compile(r"\b(\d+)\s+hours?\s+ago\b", re.IGNORECASE)


def _format_jcs_number(val: int | float) -> str:
    if isinstance(val, bool):
        return "true" if val else "false"
    if isinstance(val, int):
        return str(val)
    if not math.isfinite(val):
        raise ValueError("RFC 8785 JCS forbids NaN and Infinity")
    if val == 0.0:
        return "0"
    if val.is_integer() and abs(val) < math.ldexp(1.0, 1 + 1 + 1 + 1):
        return str(int(val))
    text = repr(float(val))
    if "e" in text or "E" in text:
        mantissa, exp_str = text.lower().split("e")
        exp = int(exp_str)
        if exp >= 0:
            text = mantissa + "e+" + str(exp)
        else:
            text = mantissa + "e-" + str(-exp)
    elif text.endswith(".0"):
        text = text[:-1 - 1]
    return text


def _serialize_jcs(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return _format_jcs_number(value)
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    if isinstance(value, (list, tuple)):
        return "[" + ",".join(_serialize_jcs(item) for item in value) + "]"
    if isinstance(value, dict):
        parts = []
        for key in sorted(str(k) for k in value.keys()):
            parts.append(
                json.dumps(key, ensure_ascii=False, separators=(",", ":"))
                + ":"
                + _serialize_jcs(value[key])
            )
        return "{" + ",".join(parts) + "}"
    raise TypeError(f"Unsupported type for RFC 8785 JCS: {type(value).__name__}")


def canonical_jcs_bytes(value: Any) -> bytes:
    """Serialize JSON-compatible ``value`` to deterministic RFC 8785 UTF-8 bytes."""
    return _serialize_jcs(value).encode("utf-8")


def jcs_sha256_hex(value: Any) -> str:
    """Compute hex SHA-256 over RFC 8785 JCS canonical bytes."""
    return hashlib.sha256(canonical_jcs_bytes(value)).hexdigest()


def verify_signal_receipt(receipt: dict[str, Any]) -> bool:
    """Verify the tamper-evident RFC 8785 JCS SHA-256 digest of a screen signal receipt."""
    if not isinstance(receipt, dict):
        return False
    claimed = receipt.get("receipt_sha256")
    if not isinstance(claimed, str) or not claimed.startswith("sha256:"):
        return False
    body = {k: v for k, v in receipt.items() if k != "receipt_sha256"}
    expected = "sha256:" + jcs_sha256_hex(body)
    return hmac.compare_digest(claimed, expected)


def sanitize_screen_text(raw_text: str) -> tuple[str, int]:
    """Scrub secrets and email PII from raw screen/DOM text and return (sanitized, redaction_count)."""
    text = raw_text or ""
    redactions = 0
    for rx, token in _REDACTION_RULES:
        text, hits = rx.subn(token, text)
        redactions += hits
    return text, redactions


def _extract_first_int(rx: re.Pattern[str], text: str) -> int:
    match = rx.search(text)
    return int(match.group(1)) if match else 0


def ingest_screen_signal_capture(
    raw_text: str,
    *,
    entity_id: str = "entity_01",
    display_name: str = "",
    platform: str = "screen_capture",
    role_fit: float | None = None,
    source_ref: str = "screen://capture",
    usable_floor_0_100: float | None = None,
    grid: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Extract and score a Computer-Use screen signal capture on 0..100 analog confidence with JCS receipt."""
    cfg = load_scoring_grid(grid)
    full_scale = float(cfg["full_scale_0_100"])
    round_digits = int(cfg["score_round_digits"])
    default_floor = float(cfg["default_usable_confidence_0_100"])
    floor_val = default_floor if usable_floor_0_100 is None else float(usable_floor_0_100)
    clamped_floor = round(max(0.0, min(full_scale, floor_val)), round_digits)

    sanitized, redaction_count = sanitize_screen_text(raw_text)
    low = sanitized.lower()

    handoff_markers = [str(m).lower() for m in cfg.get("human_handoff_markers", [])]
    matched_handoff = any(marker in low for marker in handoff_markers)
    handoff_state = "human_handoff_required" if matched_handoff else "autonomous"

    reactions = _extract_first_int(_REACTION_RX, sanitized)
    comments = _extract_first_int(_COMMENT_RX, sanitized)
    self_replies = _extract_first_int(_SELF_REPLY_RX, sanitized)

    days_match = _DAYS_AGO_RX.search(sanitized)
    hours_match = _HOURS_AGO_RX.search(sanitized)
    if days_match:
        days_since = float(int(days_match.group(1)))
    elif hours_match:
        days_since = float(int(hours_match.group(1))) / float(cfg["hours_per_day"])
    else:
        days_since = 0.0

    has_ext_link = ("http://" in low) or ("https://" in low)
    effective_fit = float(cfg["default_role_fit"]) if role_fit is None else float(role_fit)

    synthesized_record = {
        "entity_id": entity_id,
        "display_name": display_name or entity_id,
        "platform": platform,
        "sample_text": sanitized,
        "role_fit": effective_fit,
        "reactions": reactions,
        "comments_received": comments,
        "self_thread_replies": self_replies,
        "days_since_active": days_since,
        "has_external_link_in_post": has_ext_link,
    }
    scored = score_lead_record(synthesized_record, cfg)

    grounding = max(
        0.0,
        min(
            full_scale,
            full_scale - redaction_count * float(cfg["redaction_grounding_penalty_0_100"]),
        ),
    )
    blended = (
        float(cfg["screen_score_blend_weight"]) * float(scored["score_4f"])
        + float(cfg["screen_grounding_blend_weight"]) * grounding
    )
    signal_conf = round(max(0.0, min(full_scale, blended)), round_digits) if sanitized.strip() else 0.0

    is_handoff = handoff_state == "human_handoff_required"
    usable_at_floor = (not is_handoff) and (signal_conf >= clamped_floor)
    if is_handoff:
        manifold_band = "human_handoff_required"
    elif usable_at_floor:
        manifold_band = "usable_primary"
    else:
        manifold_band = "retained_subfloor_manifold"

    max_excerpt = int(cfg["max_excerpt_chars"])
    compact_excerpt = " ".join(sanitized.split())[:max_excerpt]

    body: dict[str, Any] = {
        "schema": str(cfg["receipt_schema_id"]),
        "source_ref": str(source_ref),
        "entity_id": str(entity_id),
        "platform": str(platform),
        "handoff_state": handoff_state,
        "usable_floor_0_100": clamped_floor,
        "signal_confidence_0_100": signal_conf,
        "score_4f": float(scored["score_4f"]),
        "screen_grounding_0_100": round(grounding, round_digits),
        "redaction_count": redaction_count,
        "usable_at_floor": usable_at_floor,
        "manifold_band": manifold_band,
        "tier": scored["tier"],
        "archetype": scored["archetype"],
        "tactics": scored["tactics"],
        "factors": scored["factors"],
        "extracted_metrics": {
            "reactions": reactions,
            "comments_received": comments,
            "self_thread_replies": self_replies,
            "days_since_active": round(days_since, round_digits),
        },
        "sanitized_excerpt": compact_excerpt,
    }
    digest = "sha256:" + jcs_sha256_hex(body)
    return {**body, "receipt_sha256": digest}
