# Attribution, Prior Art, and Originality Notice

This repository contains **original, clean-room Python standard library implementations** released under the MIT License ([LICENSE](LICENSE)). No third-party source code, proprietary CRM data, or real personal data are copied or vendored into `lead_scorer/`, `config/`, or `examples/`.

| Concept Used | Foundational Author(s) / Standard | Reference | Our Implementation |
| --- | --- | --- | --- |
| Multi-Attribute Utility & Weighted Factor Scoring | R. L. Keeney, H. Raiffa (1976) | *Decisions with Multiple Objectives: Preferences and Value Tradeoffs* | Grid-weighted additive combination of normalized `icp_fit`, `pain_intent`, `engagement_authority`, and `recency` into `0-100` `score_4f` in `lead_scorer/scoring.py`. |
| Recency & Log-Damped Engagement Scoring | J. A. Bult, T. Wansbeek (1995); classic RFM response modeling | Direct-response Recency-Frequency-Engagement literature | Linear 90-day recency decay (`recency_norm`) and `math.log1p` authority damping (`eng_norm`) in `lead_scorer/scoring.py`. |
| Conversational Thread Mechanics Classification | Publicly observable social-discussion structure | Hook, link-suppression, thread-reply, and comment/DM CTA taxonomy | Offline JSON keyword and structural flags (`detect_tactics()` and `archetype`) evaluated strictly on user-supplied records. |

Please report any missing attribution or license notice issue via the repository issue tracker.
