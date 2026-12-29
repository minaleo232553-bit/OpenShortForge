import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engagement import PlanError, check_plan


class EngagementTests(unittest.TestCase):
    def setUp(self):
        self.script = json.loads((ROOT / "examples/park-story.json").read_text())
        self.plan = json.loads((ROOT / "examples/park-engagement.json").read_text())

    def rejects(self, expression):
        with self.assertRaisesRegex(PlanError, expression):
            check_plan(self.script, self.plan)

    def test_example_plan(self):
        report = check_plan(self.script, self.plan)
        self.assertEqual(report["status"], "planning_checks_passed")
        self.assertEqual(report["closed_curiosity_loops"], 1)
        self.assertEqual(report["planned_beats"], 5)
        self.assertGreater(len(report["manual_review_required"]), 0)
        self.assertNotIn("publication_approved", report)

    def test_duration_mismatch(self):
        self.plan["duration"] = 15
        self.rejects("durations must match")

    def test_late_hook(self):
        self.plan["hook"].update({"start": 1.5, "medium": "visual"})
        self.rejects("first second")

    def test_invented_spoken_evidence(self):
        self.plan["hook"]["evidence"] = "Not in the script."
        self.rejects("actual whole script segment")

    def test_unanswered_curiosity(self):
        self.plan["retention"]["open_loops"][0]["closes_at"] = 17
        self.rejects("close every promised loop")

    def test_hook_loop_must_close_during_payoff(self):
        self.plan["retention"]["open_loops"][0]["closes_at"] = 8
        self.rejects("close during payoff")

    def test_no_pattern_interruption(self):
        self.plan["retention"]["beats"][2]["kind"] = "progress"
        self.rejects("purposeful pattern interruption")

    def test_turning_point_after_payoff(self):
        self.plan["story"]["turning_points"][0]["time"] = 15
        self.rejects("before payoff")

    def test_cta_cannot_precede_delivered_payoff(self):
        self.plan["comments"]["start"] = 13
        self.rejects("must follow")

    def test_debate_needs_two_distinct_perspectives(self):
        self.plan["comments"]["mode"] = "constructive_debate"
        self.plan["comments"]["perspectives"] = ["Green space", " green space "]
        self.rejects("distinct entries")

    def test_debate_needs_genuine_tradeoff(self):
        self.plan["comments"]["mode"] = "constructive_debate"
        self.rejects("tradeoff")

    def test_cli_valid_report_and_invalid_nonzero(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            script = root / "script.json"
            plan = root / "plan.json"
            output = root / "report.json"
            script.write_text(json.dumps(self.script))
            plan.write_text(json.dumps(self.plan))
            cmd = [sys.executable, str(ROOT / "engagement.py"), str(script), str(plan), "--output", str(output)]
            finished = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(finished.returncode, 0, finished.stderr)
            self.assertEqual(json.loads(output.read_text())["status"], "planning_checks_passed")
            self.plan["comments"]["question"] = "A different question?"
            plan.write_text(json.dumps(self.plan))
            output.unlink()
            finished = subprocess.run(cmd, capture_output=True, text=True)
            self.assertNotEqual(finished.returncode, 0)
            self.assertIn("must contain the comment question", finished.stderr)
            self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
