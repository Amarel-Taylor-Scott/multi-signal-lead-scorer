---
name: multi-signal-lead-scorer
description: Pure-stdlib 4-factor multi-signal entity scorer and Computer-Use screen signal refinery producing continuous 0-100 analog confidence scores (70.0 default usable floor) and RFC 8785 JCS SHA-256 receipts.
---

# multi-signal-lead-scorer

Use this skill to rank structured prospect or community-engagement records offline using a transparent 4-factor `0-100` scoring grid (`icp_fit`, `pain_intent`, `engagement_authority`, `recency`) or to refine raw Computer-Use screen/DOM signal captures into OS-14 sanitized `0-100` analog confidence receipts (`70.0` default usable floor).

## Guarantees and Scope

- Pure Python 3.10+ standard library (`json`, `math`, `argparse`, `hashlib`, `hmac`, `re`, `pathlib`): zero third-party dependencies, zero network calls, zero platform scraping, and zero PII persistence.
- Grid-parameterized ([config/lead_scoring_grid.json](config/lead_scoring_grid.json)): factor weights, priority band thresholds (`P0`, `P1`, `P2`), `default_usable_confidence_0_100 = 70.0`, pain-intent keywords, human-handoff challenge markers, and conversational tactic lexicons live in declarative JSON.
- Computer-Use Screen Signal Refinery (`ingest_screen_signal_capture`): scrubs API keys and emails (`[REDACTED_SECRET]`, `[REDACTED_EMAIL]`), detects anti-bot/CAPTCHA human handoff gates (`human_handoff_required`), extracts observable reaction/comment/recency cues, computes `signal_confidence_0_100` against `70.0`, and seals `receipt_sha256` over RFC 8785 JCS canonical bytes.

## Deterministic CLI Workflow

```bash
# 1. Score and rank the bundled synthetic dataset
python3 -m lead_scorer.cli --input examples/sample_leads.json --grid config/lead_scoring_grid.json

# 2. Ingest a Computer-Use screen/DOM text capture with 0-100 analog confidence + RFC 8785 JCS receipt
multi-signal-lead-scorer --screen-text-file capture.txt --entity-id acct_42 --role-fit 0.9 --usable-floor 70

# 3. Run the deterministic test suite
python3 -m pytest -q
```

## Continuous `0-100` Analog Signal & Usable Confidence Interpretation

`score_4f` and `signal_confidence_0_100` (`0.00 - 100.00`) represent continuous signal strength anchored at `default_usable_confidence_0_100 = 70.0`:

| `0-100` Score Band | Manifold / Grid Band | Operational Reading |
| --- | --- | --- |
| `75.0 - 100.0` | `usable_primary` (`P0`) | High-confidence multi-factor signal across fit, explicit pain intent, engagement, and recency |
| `70.0 - 74.99` | `usable_primary` (`P1`) | Meets default `70.0` usable floor for primary Org Brain ingestion |
| `35.0 - 69.99` | `retained_subfloor_manifold` (`P1`/`P2`) | Retained in sub-floor analog manifold with exact `0-100` score and factor breakdown |
| `0.0 - 34.99` | `retained_subfloor_manifold` (`MONITOR`) | Low current signal strength; retain passively until fresher evidence arrives |

## Reference Files

- Overview and quickstart: [README.md](README.md)
- Default scoring grid: [config/lead_scoring_grid.json](config/lead_scoring_grid.json)
- Synthetic input fixture: [examples/sample_leads.json](examples/sample_leads.json)
- LLM discovery manifest: [llms.txt](llms.txt)
- Prior art and originality notice: [ATTRIBUTION_AND_PRIOR_ART.md](ATTRIBUTION_AND_PRIOR_ART.md)
- License terms: [LICENSE](LICENSE)
