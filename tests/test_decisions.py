"""No login, scheduler, network or live posting needed."""
import json
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch
from contextlib import redirect_stdout
from io import StringIO

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "one-for-all" / "scripts"))
import check
from unique_threads import shortlist

NOW = datetime(2030, 5, 3, 9, 0, tzinfo=timezone.utc)


def reading(week=68, short=56):
    return dict(provider="codex", observed_at=NOW.isoformat(), windows={
        "weekly": dict(remaining_pct=week, reset_at=(NOW + timedelta(days=2)).isoformat()),
        "short": dict(remaining_pct=short, reset_at=(NOW + timedelta(hours=2)).isoformat())})


def assignment():
    snapshot = dict(routes={"worker": ["w"]},
                    jobs=[dict(id="help", state="ready", costs={"worker": {"w": 0.3}})],
                    pools={"w": dict(kind="weekly", remaining_pct=44, pending_pct=1,
                                     observed_at=NOW.isoformat(), subscription_only=True,
                                     reset_at=(NOW + timedelta(days=1)).isoformat())})
    plan = dict(assignments=[dict(job="help", route="worker")],
                pools={"w": dict(budget_pct=0.3, unassigned_pct=0, reserve_pct=10)})
    return dict(snapshot=snapshot, plan=plan, until=(NOW + timedelta(minutes=12)).isoformat())


class DecisionTests(unittest.TestCase):
    def test_two_windows_and_custom_reserve(self):
        for week, short, floor, expected in [(80, 29, 30, "hold"), (31, 80, 30, "hold"),
                (80, 80, 90, "hold"), (90, 72, 100, "hold"), (32, 35, 30, "draft_one")]:
            with self.subTest(week=week, short=short):
                self.assertEqual(check.standalone(reading(week, short), "codex", floor, NOW)["action"], expected)

    def test_expired_or_cached_readings(self):
        for delta in [-16, 1]:
            data = dict(reading(), observed_at=(NOW + timedelta(minutes=delta)).isoformat())
            self.assertEqual(check.standalone(data, "codex", 30, NOW)["action"], "hold")
        for minutes in (-1, 0, 4):
            data = reading()
            data["windows"]["weekly"]["reset_at"] = (NOW + timedelta(minutes=minutes)).isoformat()
            self.assertEqual(check.standalone(data, "codex", 30, NOW)["action"], "hold")

    def test_specialist_and_wrong_or_missing_provider(self):
        a = reading()
        self.assertEqual(check.standalone(a, "agy", 30, NOW)["action"], "hold")
        a["provider"] = "claude"
        a["windows"]["specialist"] = dict(a["windows"]["weekly"], remaining_pct=3)
        self.assertEqual(check.standalone(a, "claude", 30, NOW)["action"], "hold")
        del a["windows"]["short"]
        self.assertEqual(check.standalone(a, "claude", 0, NOW)["action"], "hold")

    def test_does_not_call_cli_before_confirmations(self):
        for flags in ([], ["--idle"], ["--subscription-only"]):
            with patch.object(sys, "argv", ["check", "standalone", "--provider", "agy",
                   "--reserve", "30", *flags]), patch.object(check, "live") as probe, redirect_stdout(StringIO()):
                self.assertEqual(check.main(), 2)
                probe.assert_not_called()

    def test_bad_input_is_quiet(self):
        for sample in ("{}", "private-text", '{"windows":{},"windows":{}}', "null"):
            with patch.object(sys, "stdin", StringIO(sample)), patch.object(sys, "argv", ["check",
                "standalone", "--provider", "codex", "--reserve", "25", "--idle", "--subscription-only",
                "--snapshot"]), redirect_stdout(StringIO()) as output:
                self.assertEqual(check.main(), 2)
                self.assertEqual(json.loads(output.getvalue())["action"], "hold")
                self.assertNotIn("private-text", output.getvalue())

    def test_assigned_not_charged_twice(self):
        with patch.object(check, "live") as probe:
            self.assertEqual(check.mesh(assignment(), "help", "worker", 30, NOW)["action"], "draft_one")
            probe.assert_not_called()

    def test_wrong_owner_no_grant_expired_over_budget_or_busy(self):
        for job, route, delay in [("wrong", "worker", 0), ("help", "other", 0), ("help", "worker", 13)]:
            self.assertEqual(check.mesh(assignment(), job, route, 30,
                             NOW + timedelta(minutes=delay))["action"], "hold")
        for field, value in (("remaining_pct",31), ("pending_pct",22), ("subscription_only",False)):
            data = assignment()
            data["snapshot"]["pools"]["w"][field] = value
            self.assertEqual(check.mesh(data, "help", "worker", 30, NOW)["action"], "hold")
        data = assignment()
        data["plan"]["pools"]["w"]["budget_pct"] = .2
        self.assertEqual(check.mesh(data, "help", "worker", 30, NOW)["action"], "hold")

    def test_same_pool_respects_other_allocations(self):
        data = assignment()
        data["snapshot"]["jobs"].append(dict(id="other", state="ready", costs={"worker":{"w":13}}))
        data["plan"]["assignments"].append(dict(job="other", route="worker"))
        data["plan"]["pools"]["w"]["budget_pct"] = 14
        self.assertEqual(check.mesh(data, "help", "worker", 30, NOW)["action"], "hold")

    def test_recheck_on_each_wake_after_reset(self):
        calls = []
        for value in [reading(20), reading(67), reading(87, 22)]:
            if check.standalone(value, "codex", 30, NOW)["action"] == "draft_one":
                calls.append("draft")
        self.assertEqual(calls, ["draft"])

    def test_multiple_links_one_thread(self):
        a = "https://github.com/demo/app/issues/12"
        got = shortlist({"seen":[a], "urls":[a+"#issuecomment-4", a+"1", a+"1?utm_source=a",
                         "https://redd.it/a1", "https://www.reddit.com/r/demo/comments/a1/first/"]})
        self.assertEqual(got, {"inspect":[2,4], "duplicate":[1,3,5]})
