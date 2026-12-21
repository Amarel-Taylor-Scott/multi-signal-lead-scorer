# multi-signal-lead-scorer

Stdlib-only 4-factor ICP lead scoring engine and social engagement mechanics analyzer (`icp_fit`, `pain_intent`, `engagement_authority`, `recency`), emitting continuous `0-100` analog signal scores (`score_4f`), promoter archetype classifications, and engagement-tactic tags.

## Features

- **Continuous `0-100` 4-Factor Composite Scoring (`config/lead_scoring_grid.json`):** Transparent weights combining `icp_fit`, `pain_intent`, `engagement_authority` (`log1p`-damped reactions, comments, and thread replies), and `recency` into a `0.00 - 100.00` `score_4f` analog signal mapped across `P0` / `P1` / `P2` / `MONITOR` priority bands.
- **Engagement Mechanics Intelligence:** Detects `question_hook`, `contrarian_or_pain_hook`, `comment_keyword_trigger`, `dm_cta_funnel`, `link_free_main_post`, and `active_thread_reply_nurturing`, plus operator archetypes (`comment_dm_funnel_operator`, `group_engagement_driver`, `general_participant`).
- **Zero PII / Zero Scraping Lock-In:** Operates strictly offline on structured JSON inputs you provide; ships with synthetic demo data only (`examples/sample_leads.json`).

## Quickstart

```bash
python3 -m lead_scorer.cli --input examples/sample_leads.json --grid config/lead_scoring_grid.json
python3 -m unittest discover -s tests -v
```

## Continuous `0-100` Analog Signal Interpretation

`score_lead_record()` computes normalized factor signals in `[0.0, 1.0]` and emits `score_4f` on a `0-100` continuous scale alongside disaggregated factor weights (`factors.icp_fit`, `factors.pain_intent`, `factors.engagement_authority`, `factors.recency`). Downstream workflows can consume `score_4f` directly as a continuous `0-100` Signal Strength input or route via configurable grid bands (`P0 >= 75.0`, `P1 >= 55.0`, `P2 >= 35.0`, `MONITOR < 35.0`).

## Reference Artifacts

- Agent Skill specification: [SKILL.md](SKILL.md)
- LLM context index: [llms.txt](llms.txt)
- Prior art & clean-room attribution: [ATTRIBUTION_AND_PRIOR_ART.md](ATTRIBUTION_AND_PRIOR_ART.md)

## Ecosystem, Live Browser Playgrounds & Hosted Org Brain

- **Open-Core Analog Org Brain Generator:** [Amarel-Taylor-Scott/org-brain-generator](https://github.com/Amarel-Taylor-Scott/org-brain-generator)
- **Zero-Upload Browser Playgrounds:** [amarel-taylor-scott.github.io/playgrounds](https://amarel-taylor-scott.github.io/playgrounds/)
- **Free Zero-Login Policy Contradiction Shield:** [teleionlabs.com/grader](https://teleionlabs.com/grader)
- **Managed Multi-Workspace Analog `0-100` Org Brain:** [teleionlabs.com/pricing](https://teleionlabs.com/pricing)

## License

Licensed under the [MIT License](LICENSE).
