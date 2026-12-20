import json
import unittest
from pathlib import Path

from lead_scorer.scoring import score_and_rank


class LeadScorerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.grid = json.loads(Path("config/lead_scoring_grid.json").read_text(encoding="utf-8"))
        self.sample = json.loads(Path("examples/sample_leads.json").read_text(encoding="utf-8"))

    def test_4f_scoring_ranks_active_high_pain_builder_p0(self) -> None:
        ranked = score_and_rank(self.sample["records"], self.grid)
        self.assertEqual(ranked[0]["entity_id"], "demo_creator_01")
        self.assertEqual(ranked[0]["tier"], "P0")
        self.assertIn("link_free_main_post", ranked[0]["tactics"])
        self.assertIn("active_thread_reply_nurturing", ranked[0]["tactics"])
        self.assertEqual(ranked[1]["archetype"], "comment_dm_funnel_operator")
        self.assertEqual(ranked[-1]["tier"], "MONITOR")


if __name__ == "__main__":
    unittest.main()
