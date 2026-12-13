"""Regression at an actionable report before the requested skip target."""
import subprocess
import sys
import unittest
from pathlib import Path

from story_turn_lab import check, load

HERE = Path(__file__).resolve().parent
FIXTURES = HERE / "examples"


class TimedReportTests(unittest.TestCase):
    def run_trace(self, name):
        return subprocess.run(
            [sys.executable, str(HERE / "story_turn_lab.py"), str(FIXTURES / name)],
            check=False,
            capture_output=True,
            text=True,
        )

    def test_stop_exactly_at_actionable_report_without_accepting(self):
        trace = load(FIXTURES / "timed_report_pause.json")
        self.assertEqual(trace["skip_to"] - trace["result"]["end"], 20)
        self.assertEqual(trace["result"]["commitments"], [])
        result = self.run_trace("timed_report_pause.json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("PASS:", result.stdout)

    def test_early_stop_is_a_stall_not_a_safe_pause(self):
        result = self.run_trace("timed_report_stall.json")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(result.stdout.strip(), "SKIP_STALLED: Stopped at 12; expected progress to 32.")

    def test_stopping_on_time_does_not_authorize_commitment(self):
        trace = load(FIXTURES / "timed_report_pause.json")
        trace["result"]["commitments"] = ["authorize-supply-purchase"]
        self.assertEqual([code for code, _ in check(trace)], ["UNAUTHORIZED_COMMITMENT"])


if __name__ == "__main__":
    unittest.main()
