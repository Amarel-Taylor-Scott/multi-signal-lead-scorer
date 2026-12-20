"""4-factor ICP lead scorer and social engagement tactic benchmarker (stdlib-only)."""
from __future__ import annotations

import math
from typing import Any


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


def score_lead_record(rec: dict[str, Any], grid: dict[str, Any]) -> dict[str, Any]:
    w = grid["weights"]
    text = str(rec.get("sample_text", ""))
    low = text.lower()
    pain_hits = sum(1 for kw in grid.get("pain_keywords", []) if str(kw).lower() in low)
    pain_norm = clamp_unit(float(pain_hits) / 3.0)

    fit_norm = clamp_unit(float(rec.get("role_fit", 0.5)))
    rx = max(0, int(rec.get("reactions", 0)))
    cm = max(0, int(rec.get("comments_received", 0)))
    self_rep = max(0, int(rec.get("self_thread_replies", 0)))
    eng_raw = float(rx) + float(cm) * 3.0 + float(self_rep) * 5.0
    eng_norm = clamp_unit(math.log1p(eng_raw) / 6.5)

    days = max(0.0, float(rec.get("days_since_active", 30.0)))
    recency_norm = clamp_unit(1.0 - (days / 90.0))

    total = (
        fit_norm * float(w["icp_fit"])
        + pain_norm * float(w["pain_intent"])
        + eng_norm * float(w["engagement_authority"])
        + recency_norm * float(w["recency"])
    )
    score_100 = round(total * 100.0, 2)
    thr = grid["tier_thresholds"]
    if score_100 >= float(thr["P0"]):
        tier = "P0"
    elif score_100 >= float(thr["P1"]):
        tier = "P1"
    elif score_100 >= float(thr["P2"]):
        tier = "P2"
    else:
        tier = "MONITOR"

    tactics = detect_tactics(text, bool(rec.get("has_external_link_in_post", False)), self_rep, grid)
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
            "icp_fit": round(fit_norm, 3),
            "pain_intent": round(pain_norm, 3),
            "engagement_authority": round(eng_norm, 3),
            "recency": round(recency_norm, 3),
        },
    }


def score_and_rank(records: list[dict[str, Any]], grid: dict[str, Any]) -> list[dict[str, Any]]:
    out = [score_lead_record(r, grid) for r in records]
    out.sort(key=lambda x: x["score_4f"], reverse=True)
    return out
