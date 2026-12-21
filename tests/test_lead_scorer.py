from __future__ import annotations

import ast
import contextlib
import io
import json
import re
import tempfile
import unittest
from pathlib import Path

from lead_scorer import (
    canonical_jcs_bytes,
    cli,
    ingest_screen_signal_capture,
    score_and_rank,
    verify_signal_receipt,
)

REPO_ROOT = Path(__file__).resolve().parent.parent


class LeadScorerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.grid = json.loads((REPO_ROOT / "config" / "lead_scoring_grid.json").read_text(encoding="utf-8"))
        self.sample = json.loads((REPO_ROOT / "examples" / "sample_leads.json").read_text(encoding="utf-8"))

    def test_4f_scoring_ranks_active_high_pain_builder_p0(self) -> None:
        ranked = score_and_rank(self.sample["records"], self.grid)
        self.assertEqual(ranked[0]["entity_id"], "demo_creator_01")
        self.assertEqual(ranked[0]["tier"], "P0")
        self.assertIn("link_free_main_post", ranked[0]["tactics"])
        self.assertIn("active_thread_reply_nurturing", ranked[0]["tactics"])
        self.assertEqual(ranked[1]["archetype"], "comment_dm_funnel_operator")
        self.assertEqual(ranked[-1]["tier"], "MONITOR")

    def test_screen_signal_capture_70_floor_redaction_and_jcs_receipt(self) -> None:
        raw_screen = (
            "Our engineering context is scattered across 14 folders; how do you automate an org brain? "
            "Contact ops@example.com or token sk-liveSecret987654321. "
            "64 reactions 22 comments 3 author replies 2 days ago"
        )
        receipt = ingest_screen_signal_capture(
            raw_screen,
            entity_id="screen_acct_01",
            role_fit=0.95,
            source_ref="screen://thread-42",
        )
        self.assertEqual(receipt["schema"], "universal.screen_entity_signal_receipt.v1")
        self.assertEqual(receipt["usable_floor_0_100"], 70.0)
        self.assertEqual(receipt["redaction_count"], 2)
        self.assertNotIn("ops@example.com", receipt["sanitized_excerpt"])
        self.assertNotIn("sk-liveSecret", receipt["sanitized_excerpt"])
        self.assertTrue(receipt["usable_at_floor"])
        self.assertEqual(receipt["manifold_band"], "usable_primary")
        self.assertEqual(receipt["extracted_metrics"]["reactions"], 64)
        self.assertEqual(receipt["extracted_metrics"]["comments_received"], 22)
        self.assertTrue(verify_signal_receipt(receipt))

        tampered = dict(receipt, signal_confidence_0_100=99.9)
        self.assertFalse(verify_signal_receipt(tampered))

    def test_screen_signal_human_handoff_gate_fails_closed(self) -> None:
        challenge_screen = "Verify you are human - Cloudflare Turnstile security check required."
        receipt = ingest_screen_signal_capture(challenge_screen, entity_id="gated_01", role_fit=0.9)
        self.assertEqual(receipt["handoff_state"], "human_handoff_required")
        self.assertFalse(receipt["usable_at_floor"])
        self.assertEqual(receipt["manifold_band"], "human_handoff_required")
        self.assertTrue(verify_signal_receipt(receipt))

    def test_cli_screen_text_file_and_jcs_negative_zero(self) -> None:
        self.assertEqual(canonical_jcs_bytes({"b": -0.0, "a": 1}).decode("utf-8"), '{"a":1,"b":0}')
        text = (
            "Manual context cleanup is broken; anyone else building an org brain to scale memory? "
            "80 reactions 25 comments 1 day ago"
        )
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as tmp:
            tmp.write(text)
            tmp_path = tmp.name
        try:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = cli.main(["--screen-text-file", tmp_path, "--role-fit", "0.95", "--usable-floor", "70"])
            self.assertEqual(rc, 0)
            parsed = json.loads(buf.getvalue())
            self.assertTrue(verify_signal_receipt(parsed))
        finally:
            Path(tmp_path).unlink(missing_ok=True)

    def test_zero_hardcoded_magic_literals_ast_gate(self) -> None:
        allowed = {0, 1, -1, 0.0, 1.0}
        pkg_dir = REPO_ROOT / "lead_scorer"
        violations = []
        for py_file in sorted(pkg_dir.glob("*.py")):
            tree = ast.parse(py_file.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
                    if node.value not in allowed:
                        violations.append((py_file.name, node.lineno, node.value))
                elif isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
                    if isinstance(node.operand, ast.Constant) and isinstance(node.operand.value, (int, float)):
                        if -node.operand.value not in allowed:
                            violations.append((py_file.name, node.lineno, -node.operand.value))
        self.assertEqual(violations, [])

    def test_zero_em_dash_and_no_binary_shield_language(self) -> None:
        parts = [
            "rule" + "book",
            "rule" + "boot",
            r"rule\s+" + "pack",
            r"contradiction\s+" + "shield",
            r"policy\s+" + "shield",
            r"binary\s+" + "shield",
            r"live\s+" + "approved",
            "approved" + r"\s+(?:items?|rules?|records?|policies|policy|sources?)",
        ]
        banned_re = re.compile("(" + "|".join(parts) + ")", re.IGNORECASE)
        for path in REPO_ROOT.rglob("*"):
            if not path.is_file() or ".git" in path.parts or "__pycache__" in path.parts:
                continue
            if path.name == "test_lead_scorer.py":
                continue
            if path.suffix in {".py", ".md", ".txt", ".json", ".toml", ".yml"}:
                content = path.read_text(encoding="utf-8")
                self.assertNotIn("\u2014", content, f"Em-dash in {path.relative_to(REPO_ROOT)}")
                self.assertIsNone(banned_re.search(content), f"Banned phrase in {path.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    unittest.main()
