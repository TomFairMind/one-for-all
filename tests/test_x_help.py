"""Offline fixtures only. Keep the host responsible for capacity and proof."""
import json
from datetime import datetime, timezone
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1] / "skills" / "one-for-all"
sys.path.insert(0, str(ROOT / "scripts"))
from feedback import followup
from unique_threads import shortlist, thread_key


class XTests(unittest.TestCase):
    def test_original_and_answer_are_separate_but_already_known(self):
        known = ["https://x.com/user/status/123", "https://x.com/team/status/789"]
        links = [
            "https://www.twitter.com/User/status/123?s=46&t=x",
            "https://mobile.x.com/newname/status/123/photo/1",
            "https://x.com/i/web/status/789",
            "https://x.com/i/status/123",
            "https://x.com/team/status/789/video/1",
            "https://x.com/user/status/124",
            "https://twitter.com/user/status/124#test",
        ]
        self.assertNotEqual(thread_key(known[0]), thread_key(known[1]))
        self.assertEqual(shortlist({"seen": known, "urls": links}),
                         {"duplicate": [1, 2, 3, 4, 5, 7], "inspect": [6]})

    def test_lookalikes_do_not_merge(self):
        for link in ("https://x.com.example.org/user/status/123", "https://x.com/a/status/123extra",
                     "https://x.com/a/status/１２３", "https://x.com/a/status/123/quotes"):
            self.assertNotEqual(thread_key(link), ("x", "123"))

    def test_setup_opt_in_uses_the_same_task(self):
        def render(extra):
            return json.loads(subprocess.check_output(
                [sys.executable, "-IB", str(ROOT/"scripts/setup.py"), "--provider", "codex",
                 "--reserve", "37", "--every", "6", *extra], text=True))
        base, enabled = render([]), render(["--x-help"])
        self.assertEqual((base["name"], base["every_hours"]), (enabled["name"], enabled["every_hours"]))
        self.assertNotIn("x-help.md", base["prompt"])
        self.assertNotIn("search X", base["prompt"])
        self.assertIn("search X for one unmet need", enabled["prompt"])
        self.assertLess(enabled["prompt"].index("check due feedback first"),
                        enabled["prompt"].index("check the public board"))
        self.assertIn("skip new searches", enabled["prompt"])
        self.assertIn("last confirmed feedback ID",enabled["prompt"])
        for term in ["x-help.md", "37%", "Draft only", "draft_one", "AwakeMesh", "Never automate X", "answer_at", "last_check", "including failed reads"]:
            self.assertIn(term, enabled["prompt"])

    def test_checkpoints_and_missed_windows(self):
        at = "2030-05-01T12:00:00Z"
        for day, last, expected in [(1, None, "wait"), (2, None, "review"),
                (3, 2, "wait"), (4, 2, "review"), (6, None, "review"), (6, 6, "wait"),
                (8, 6, "review"), (14, 8, "wait"), (15, 8, "review"), (23, 16, "review")]:
            prev = f"2030-05-{last:02d}T12:00:00Z" if last else None
            now = datetime(2030, 5, day, 12, tzinfo=timezone.utc)
            self.assertEqual(followup(at,"quiet",prev,now=now)["action"],expected)

    def test_failed_day_five_read_does_not_replay_or_backfill(self):
        now = datetime(2030, 5, 6, 13, tzinfo=timezone.utc)
        start = "2030-05-01T12:00:00Z"
        self.assertEqual(followup(start, "quiet", now=now)["action"], "review")
        result = followup(start, "unknown", now.isoformat(), now=now)
        self.assertEqual(result, {"action":"wait", "due":"2030-05-08T12:00:00+00:00"})

    def test_feedback_is_never_permission_to_send(self):
        for outcome in ("thanks","tried","useful","problem","unknown"):
            result = followup("2030-05-01T23:00:00+11:00",outcome,
                              now=datetime(2030,5,2,12,tzinfo=timezone.utc))
            self.assertEqual(result,{"action":"review","due":"2030-05-02T12:00:00+00:00"})
        for outcome in ("opt_out","removed","solved","withdrawn"):
            self.assertEqual(followup(None,outcome),{"action":"closed"})

    def test_invalid_or_unverified_fails_closed(self):
        for record in [{}, {"answer_at":"2030-02-10","outcome":"thanks"},
                       {"answer_at":"1999-02-01T00:00:00Z","outcome":"draft"},
                       {"answer_at":"1999-02-01T00:00:00Z","outcome":"quiet",
                        "last_check":"1999-01-01T00:00:00Z"}]:
            result = subprocess.run([sys.executable,"-IB", str(ROOT/"scripts/feedback.py")],
                                    input=json.dumps(record), capture_output=True, text=True)
            self.assertEqual(result.returncode,2)
            self.assertEqual(json.loads(result.stdout),{"action":"hold"})
