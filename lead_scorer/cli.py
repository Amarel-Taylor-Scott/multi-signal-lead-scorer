"""CLI entrypoint for multi-signal-lead-scorer."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from lead_scorer.scoring import score_and_rank


def main() -> int:
    parser = argparse.ArgumentParser(description="Score multi-platform ICP leads and classify promoter engagement tactics.")
    parser.add_argument("--input", default="examples/sample_leads.json")
    parser.add_argument("--grid", default="config/lead_scoring_grid.json")
    args = parser.parse_args()

    grid = json.loads(Path(args.grid).read_text(encoding="utf-8"))
    payload = json.loads(Path(args.input).read_text(encoding="utf-8"))
    ranked = score_and_rank(payload.get("records", []), grid)
    print(json.dumps({"count": len(ranked), "ranked_leads": ranked}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
