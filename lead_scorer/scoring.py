"""4-factor multi-signal entity scorer and engagement mechanics analyzer (stdlib-only)."""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

_DEFAULT_GRID_PATH = Path(__file__).resolve().parent / "config" / "signal_scoring_grid.json"


def load_scoring_grid(grid_override: dict[str, Any] | None = None) -> dict[str, Any]:
    """Load declarative scoring grid defaults merged with any caller grid dict."""
    base = json.loads(_DEFAULT_GRID_PATH.read_text(encoding="utf-8"))
    if grid_override:
        merged = dict(base)
        merged.update(grid_override)
        return merged
    return base


def clamp_unit(val: float) -> float:
    return max(0.0, min(1.0, float(val)))


def detect_tactics(text: str, has_external_link: bool, self_replies: int, grid: dict[str, Any]) -> list[str]:
    low = (text or "").lower()
    tactics: list[str] = []
    for tid, kws in grid.get("tactic_keywords", {}).items():
        if any(str(k).lower() in low for k in kws):
            tactics.append(str(tid))
    if not has_external_link:
        tactics.append("link_free_main_post")
    if self_replies > 0:
        tactics.append("active_thread_reply_nurturing")
    return tactics


def score_lead_record(rec: dict[str, Any], grid: dict[str, Any] | None = None) -> dict[str, Any]:
    cfg = load_scoring_grid(grid)
    w = cfg["weights"]
    text = str(rec.get("sample_text", ""))
    low = text.lower()
    pain_hits = sum(1 for kw in cfg.get("pain_keywords", []) if str(kw).lower() in low)
    pain_denom = float(cfg["pain_hit_denominator"])
    pain_norm = clamp_unit(float(pain_hits) / pain_denom)

    default_fit = float(cfg["default_role_fit"])
    fit_norm = clamp_unit(float(rec.get("role_fit", default_fit)))
    rx = max(0, int(rec.get("reactions", 0)))
    cm = max(0, int(rec.get("comments_received", 0)))
    self_rep = max(0, int(rec.get("self_thread_replies", 0)))

    cm_weight = float(cfg["comment_weight"])
    rep_weight = float(cfg["self_reply_weight"])
    log_div = float(cfg["engagement_log_divisor"])
    eng_raw = float(rx) + float(cm) * cm_weight + float(self_rep) * rep_weight
    eng_norm = clamp_unit(math.log1p(eng_raw) / log_div)

    default_days = float(cfg["default_days_since_active"])
    horizon_days = float(cfg["recency_horizon_days"])
    days = max(0.0, float(rec.get("days_since_active", default_days)))
    recency_norm = clamp_unit(1.0 - (days / horizon_days))

    total = (
        fit_norm * float(w["icp_fit"])
        + pain_norm * float(w["pain_intent"])
        + eng_norm * float(w["engagement_authority"])
        + recency_norm * float(w["recency"])
    )
    full_scale = float(cfg["full_scale_0_100"])
    score_digits = int(cfg["score_round_digits"])
    factor_digits = int(cfg["factor_round_digits"])

    score_100 = round(total * full_scale, score_digits)
    thr = cfg["tier_thresholds"]
    if score_100 >= float(thr["P0"]):
        tier = "P0"
    elif score_100 >= float(thr["P1"]):
        tier = "P1"
    elif score_100 >= float(thr["P2"]):
        tier = "P2"
    else:
        tier = "MONITOR"

    tactics = detect_tactics(text, bool(rec.get("has_external_link_in_post", False)), self_rep, cfg)
    archetype = (
        "comment_dm_funnel_operator"
        if ("dm_cta_funnel" in tactics or "comment_keyword_trigger" in tactics)
        else ("group_engagement_driver" if self_rep > 0 else "general_participant")
    )
    return {
        "entity_id": str(rec.get("entity_id", "")),
        "display_name": str(rec.get("display_name", "")),
        "platform": str(rec.get("platform", "")),
        "score_4f": score_100,
        "tier": tier,
        "archetype": archetype,
        "tactics": tactics,
        "factors": {
            "icp_fit": round(fit_norm, factor_digits),
            "pain_intent": round(pain_norm, factor_digits),
            "engagement_authority": round(eng_norm, factor_digits),
            "recency": round(recency_norm, factor_digits),
        },
    }


def score_and_rank(records: list[dict[str, Any]], grid: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    cfg = load_scoring_grid(grid)
    out = [score_lead_record(r, cfg) for r in records]
    out.sort(key=lambda x: x["score_4f"], reverse=True)
    return out
