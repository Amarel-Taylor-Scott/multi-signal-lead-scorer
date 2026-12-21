"""CLI entrypoint for multi-signal-lead-scorer."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from lead_scorer.scoring import load_scoring_grid, score_and_rank
from lead_scorer.screen_signal_refinery import ingest_screen_signal_capture


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="multi-signal-lead-scorer",
        description="Score multi-signal entity records and Computer-Use screen "
                    "signal captures on a 0..100 analog confidence scale.",
    )
    parser.add_argument("--input", default="examples/sample_leads.json")
    parser.add_argument("--grid", default=None)
    parser.add_argument(
        "--screen-text-file",
        default=None,
        help="ingest a raw Computer-Use screen/DOM capture text file and emit an RFC 8785 JCS receipt",
    )
    parser.add_argument(
        "--entity-id",
        default="entity_01",
        help="entity identifier when using --screen-text-file",
    )
    parser.add_argument(
        "--role-fit",
        type=float,
        default=None,
        help="optional 0..1 role fit prior when using --screen-text-file",
    )
    parser.add_argument(
        "--usable-floor",
        type=float,
        default=None,
        help="usable confidence floor on 0..100 scale (default: 70.0 from grid)",
    )
    parser.add_argument(
        "--source-ref",
        default="screen://capture",
        help="provenance source identifier for --screen-text-file receipts",
    )
    args = parser.parse_args(argv)

    grid_override = (
        json.loads(Path(args.grid).read_text(encoding="utf-8"))
        if args.grid
        else None
    )
    cfg = load_scoring_grid(grid_override)
    indent_width = int(cfg["cli_json_indent"])

    if args.screen_text_file:
        raw_text = Path(args.screen_text_file).read_text(encoding="utf-8")
        receipt = ingest_screen_signal_capture(
            raw_text,
            entity_id=args.entity_id,
            role_fit=args.role_fit,
            source_ref=args.source_ref,
            usable_floor_0_100=args.usable_floor,
            grid=cfg,
        )
        print(json.dumps(receipt, ensure_ascii=False, indent=indent_width))
        return 0 if receipt["usable_at_floor"] else 1

    payload = json.loads(Path(args.input).read_text(encoding="utf-8"))
    ranked = score_and_rank(payload.get("records", []), cfg)
    print(json.dumps({"count": len(ranked), "ranked_leads": ranked}, indent=indent_width))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
