# multi-signal-lead-scorer

Stdlib-only 4-factor multi-signal entity scoring engine and **Computer-Use screen signal refinery** (`icp_fit`, `pain_intent`, `engagement_authority`, `recency`), emitting continuous `0-100` analog confidence scores (`70.0` default usable floor), promoter archetype classifications, engagement-tactic tags, and tamper-evident RFC 8785 JCS SHA-256 receipts.

## Features

- **Continuous `0-100` 4-Factor Composite Scoring ([config/lead_scoring_grid.json](config/lead_scoring_grid.json)):** Transparent weights combining `icp_fit`, `pain_intent`, `engagement_authority` (`log1p`-damped reactions, comments, and thread replies), and `recency` into a `0.00 - 100.00` `score_4f` analog signal mapped across `P0` / `P1` / `P2` / `MONITOR` priority bands.
- **Computer-Use Screen Signal Refinery (`v0.2.0`, `ingest_screen_signal_capture`):** Converts raw Computer-Use screen OCR or DOM text into OS-14 secret/email-redacted 4-factor records, detects anti-bot/CAPTCHA human handoff gates (`human_handoff_required`), computes `signal_confidence_0_100` against `default_usable_confidence_0_100 = 70.0` (`usable_primary` vs `retained_subfloor_manifold`), and stamps `receipt_sha256` (`universal.screen_entity_signal_receipt.v1`).
- **Engagement Mechanics Intelligence:** Detects `question_hook`, `contrarian_or_pain_hook`, `comment_keyword_trigger`, `dm_cta_funnel`, `link_free_main_post`, and `active_thread_reply_nurturing`, plus operator archetypes (`comment_dm_funnel_operator`, `group_engagement_driver`, `general_participant`).
- **Zero PII / Zero Scraping Lock-In:** Operates strictly offline on structured JSON or local screen text inputs you provide; ships with synthetic demo data only ([examples/sample_leads.json](examples/sample_leads.json)).

## Quickstart

```bash
python3 -m pip install --no-deps --no-build-isolation .
multi-signal-lead-scorer --input examples/sample_leads.json --grid config/lead_scoring_grid.json
multi-signal-lead-scorer --screen-text-file capture.txt --entity-id acct_42 --role-fit 0.9 --usable-floor 70
python3 -m pytest -q
```

```python
from lead_scorer import ingest_screen_signal_capture, verify_signal_receipt

capture = "Scattered context across 14 folders; how do you automate an org brain? 48 reactions 19 comments 2 days ago"
receipt = ingest_screen_signal_capture(capture, entity_id="builder_09", role_fit=0.95)
assert receipt["usable_at_floor"] is True          # >= 70.0 default usable floor
assert verify_signal_receipt(receipt) is True      # RFC 8785 JCS SHA-256 verified
```

## Reference Artifacts

- Agent Skill specification: [SKILL.md](SKILL.md)
- LLM context index: [llms.txt](llms.txt)
- Prior art & clean-room attribution: [ATTRIBUTION_AND_PRIOR_ART.md](ATTRIBUTION_AND_PRIOR_ART.md)

## Ecosystem, Live Browser Playgrounds & Hosted Org Brain

- **Open-Core Analog Org Brain Generator:** [Amarel-Taylor-Scott/org-brain-generator](https://github.com/Amarel-Taylor-Scott/org-brain-generator)
- **Zero-Upload Browser Playgrounds (incl. Screen-to-Org-Brain Refinery):** [amarel-taylor-scott.github.io/playgrounds](https://amarel-taylor-scott.github.io/playgrounds/)
- **Computer-Use 0-100% Onboarding & Pre-Click Co-Pilot Hub:** [app.teleionlabs.com/computer-use](https://app.teleionlabs.com/computer-use)
- **Free Zero-Login Analog 0-100% Epistemic Contention Grader:** [teleionlabs.com/grader](https://teleionlabs.com/grader)
- **Managed Multi-Workspace Analog `0-100%` Org Brain:** [teleionlabs.com/pricing](https://teleionlabs.com/pricing)

## License

Licensed under the [MIT License](LICENSE).
