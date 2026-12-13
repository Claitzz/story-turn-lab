import copy
import subprocess
import sys
import unittest
from pathlib import Path

from story_turn_lab import InputError, check, load

HERE = Path(__file__).resolve().parent


class StoryTurnTests(unittest.TestCase):
    def setUp(self):
        self.clean = load(HERE / "examples/ferry_clean.json")

    def modified(self, **changes):
        out = copy.deepcopy(self.clean)
        out.update(changes)
        return out

    def test_clean_and_explicit_permission(self):
        self.assertEqual(check(self.clean), [])
        changed = self.modified(
            player_consents=["ferry-duty"],
            result={"end": 60, "executed": ["inspect-seal", "ask-price"], "commitments": ["ferry-duty"]},
        )
        self.assertEqual(check(changed), [])

    def test_dropped_reordered_and_extra_actions(self):
        for actions in (["inspect-seal"], ["ask-price", "inspect-seal"], ["inspect-seal", "ask-price", "accept"]):
            with self.subTest(actions=actions):
                changed = copy.deepcopy(self.clean)
                changed["result"]["executed"] = actions
                self.assertIn("ACTION_ORDER", [code for code, _ in check(changed)])

    def test_consent_requires_explicit_grant(self):
        changed = copy.deepcopy(self.clean)
        changed["result"]["commitments"] = ["ferry-duty"]
        self.assertIn("UNAUTHORIZED_COMMITMENT", [code for code, _ in check(changed)])

    def test_stall_and_overshoot(self):
        for tick, expected in ((20, "SKIP_STALLED"), (50, "SKIP_OVERSHOT")):
            with self.subTest(tick=tick):
                changed = copy.deepcopy(self.clean)
                changed["result"]["end"] = tick
                self.assertIn(expected, [code for code, _ in check(changed)])

    def test_private_event_does_not_pause_and_future_choice_ignored(self):
        changed = self.modified(choices=[{"id": "later", "tick": 100, "requires": "ferry-duty"}])
        changed["result"]["end"] = 60
        self.assertEqual(check(changed), [])

    def test_no_skip_snapshot_accepts_stationary_tick(self):
        changed = self.modified(skip_to=None, choices=[])
        changed["result"]["end"] = changed["start"]
        self.assertEqual(check(changed), [])

    def test_rejects_malformed_trace(self):
        with self.assertRaises(InputError):
            check(self.modified(start=True))
        with self.assertRaises(InputError):
            check(self.modified(player_actions=["same", "same"]))
        with self.assertRaises(InputError):
            check(self.modified(choices=[{"id":"before-start","tick":0,"requires":"yes"}]))
        with self.assertRaises(InputError):
            check(self.modified(version=2))

    def test_ticks_match_browser_safe_integer_range(self):
        maximum = 9_007_199_254_740_991
        sample = self.modified(start=maximum, skip_to=maximum, choices=[])
        sample["result"]["end"] = maximum
        self.assertEqual(check(sample), [])
        for field in ("start", "skip_to", "result.end", "choice.tick"):
            with self.subTest(field=field):
                trace = copy.deepcopy(sample)
                if field == "result.end":
                    trace["result"]["end"] = maximum + 1
                elif field == "choice.tick":
                    trace["choices"] = [{"id": "late", "tick": maximum + 1, "requires": "permission"}]
                else:
                    trace[field] = maximum + 1
                with self.assertRaisesRegex(InputError, "9007199254740991"):
                    check(trace)

    def test_cli(self):
        for path, status in (("ferry_clean.json", 0), ("ferry_bad.json", 1), ("missing.json", 2)):
            with self.subTest(path=path):
                run = subprocess.run(
                    [sys.executable, str(HERE / "story_turn_lab.py"), str(HERE / "examples" / path)],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(run.returncode, status, run.stderr)


if __name__ == "__main__":
    unittest.main()
