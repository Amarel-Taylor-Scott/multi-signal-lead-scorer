---
name: multi-signal-lead-scorer
description: Pure-stdlib 4-factor ICP lead scoring and social engagement mechanics analyzer producing continuous 0-100 composite signal scores, archetype classifications, and engagement-tactic tags from structured JSON.
---

# multi-signal-lead-scorer

Use this skill to rank structured prospect or community-engagement records offline using a transparent 4-factor `0-100` scoring grid (`icp_fit`, `pain_intent`, `engagement_authority`, `recency`) and classify observable conversational funnel mechanics.

## Guarantees and Scope

- Pure Python 3.10+ standard library (`json`, `math`, `argparse`, `pathlib`): zero third-party dependencies, zero network calls, zero platform scraping, and zero PII persistence.
- Grid-parameterized (`config/lead_scoring_grid.json`): factor weights, priority band thresholds (`P0`, `P1`, `P2`), pain-intent keywords, and conversational tactic lexicons live in declarative JSON.
- Deterministic and explainable: every scored record returns both the `0-100` composite `score_4f` and the four `[0.0, 1.0]` normalized component factor signals.

## Deterministic CLI Workflow

```bash
# 1. Score and rank the bundled synthetic lead dataset
python3 -m lead_scorer.cli --input examples/sample_leads.json --grid config/lead_scoring_grid.json

# 2. Score a custom JSON payload ({"records": [...]}) with a custom grid
python3 -m lead_scorer.cli --input /path/to/leads.json --grid config/lead_scoring_grid.json

# 3. Run the deterministic unit test suite
python3 -m unittest discover -s tests -v
```

## Continuous `0-100` Analog Signal Interpretation

`score_4f` (`0.00 - 100.00`) represents composite ICP and Pain-Intent Signal Strength. Inspect the four underlying normalized factors alongside `score_4f` to distinguish high-fit quiet accounts from high-volume low-fit broadcasters:

| `0-100` `score_4f` Band | Default Grid Tier | Epistemic & Operational Signal Reading |
| --- | --- | --- |
| `75.0 - 100.0` | `P0` | High-Confidence Grounded Signal across role fit, explicit pain intent, active engagement, and recency |
| `55.0 - 74.99` | `P1` | Strong multi-factor signal strength; prioritize contextual follow-up or deeper qualification |
| `35.0 - 54.99` | `P2` | Moderate or single-axis signal contention (e.g., high role fit with stale recency or low pain expression) |
| `0.0 - 34.99` | `MONITOR` | Low current signal strength; retain passively until fresher intent evidence arrives |

## Reference Files

- Overview and quickstart: [README.md](README.md)
- Default scoring grid: [config/lead_scoring_grid.json](config/lead_scoring_grid.json)
- Synthetic input fixture: [examples/sample_leads.json](examples/sample_leads.json)
- LLM discovery manifest: [llms.txt](llms.txt)
- Prior art and originality notice: [ATTRIBUTION_AND_PRIOR_ART.md](ATTRIBUTION_AND_PRIOR_ART.md)
- License terms: [LICENSE](LICENSE)
