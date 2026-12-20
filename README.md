# multi-signal-lead-scorer

Stdlib-only 4-factor ICP lead scoring engine and social promoter engagement analyzer (`icp_fit`, `pain_intent`, `engagement_authority`, `recency`), with promoter archetype classification and engagement-tactic tagging.

## Features
- **4-Factor Composite Scoring (`config/lead_scoring_grid.json`):** Transparent weights assigning `P0` / `P1` / `P2` / `MONITOR` tiers.
- **Engagement Mechanics Intelligence:** Detects `question_hook`, `contrarian_or_pain_hook`, `comment_keyword_trigger`, `dm_cta_funnel`, `link_free_main_post`, and `active_thread_reply_nurturing`.
- **Zero PII / Zero Scraping Lock-In:** Operates strictly on structured JSON inputs you provide; ships with synthetic demo data only.

## Quickstart
```bash
python3 -m lead_scorer.cli --input examples/sample_leads.json --grid config/lead_scoring_grid.json
python3 -m unittest discover -s tests -v
```

---

## Ecosystem & Related Work

Built as part of the open tooling suite by **Taylor Amarel** / **Teleion Labs**:

- **Hosted Multi-Agent Org-Brain:** [teleionlabs.com](https://teleionlabs.com)
- **Public Benchmarks & Portfolio:** [benchmarks.teleionlabs.com/portfolio/](https://benchmarks.teleionlabs.com/portfolio/)
- **AI Prompting & Workflows Newsletter:** [luxeprompting.com](https://luxeprompting.com)
- **Company & Market Research Briefings:** [lotsofcompanies.com](https://lotsofcompanies.com)

Licensed under the [MIT License](LICENSE).
