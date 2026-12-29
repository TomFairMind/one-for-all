"""Offline quota reader tests using synthetic CLI responses."""

import io
import json
import sys
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "one-for-all" / "scripts"))
import read_quota


WEEK = dict(windowDurationMins=10080, usedPercent=40, resetsAt=1893456000)
SHORT = dict(WEEK, windowDurationMins=300, usedPercent=65)
AGY_WEEK = dict(window="weekly", remaining_fraction=0.8825, reset_time="2030-01-01T00:00:00Z")
AGY_SHORT = dict(window="5h", remaining_fraction=0.49, reset_time="2030-01-01T13:00:00+13:00")
RESET = "2030-01-01T00:00:00+00:00"


def codex_data(**changes):
    pool = dict(primary=SHORT, secondary=WEEK, credits="omit-me")
    pool.update(changes)
    return {"rateLimitsByLimitId": {"codex": pool}, "accountId": "omit-me"}


def agy_data(*buckets):
    group = {"name": "Gemini Models", "buckets": buckets}
    return {"status": "SUCCESS", "command": {"data": {"groups": [group]}}}


class QuotaReaderTests(unittest.TestCase):
    def test_codex_used_percent_and_weekly_only(self):
        both = read_quota.codex(codex_data())
        self.assertEqual(both["short"], {"remaining_pct": 35, "reset_at": RESET})
        self.assertEqual(both["weekly"], {"remaining_pct": 60, "reset_at": RESET})
        self.assertEqual(read_quota.codex(codex_data(primary=None)), {"weekly": both["weekly"]})

    def test_codex_rejects_invalid_or_unavailable_quota(self):
        for item in (None, SHORT, dict(WEEK, disabled=True), dict(WEEK, resetsAt=True),
                     dict(WEEK, windowDurationMins=1440), dict(WEEK, usedPercent=True),
                     dict(WEEK, usedPercent=101), dict(WEEK, usedPercent=float("nan"))):
            with self.subTest(item=item), self.assertRaises((ValueError, KeyError)):
                read_quota.codex(codex_data(secondary=item))
        for allowed in (None, False):
            with self.subTest(allowed=allowed), self.assertRaises(ValueError):
                read_quota.codex(dict(codex_data(), ordinaryUsageAllowed=allowed))

    def test_agy_fractions_and_time_zones(self):
        windows = read_quota.agy(agy_data(AGY_WEEK, AGY_SHORT))
        self.assertEqual(windows["weekly"], {"remaining_pct": 88.25, "reset_at": RESET})
        self.assertEqual(windows["short"], {"remaining_pct": 49, "reset_at": RESET})

    def test_agy_requires_two_valid_windows(self):
        for item in (AGY_SHORT, dict(AGY_WEEK, disabled=True), dict(AGY_WEEK, window="daily"),
                     dict(AGY_WEEK, remaining_fraction=10), dict(AGY_WEEK, remaining_fraction=True),
                     dict(AGY_WEEK, reset_time="2030-01-01T00:00:00")):
            with self.subTest(item=item), self.assertRaises((ValueError, KeyError)):
                read_quota.agy(agy_data(AGY_SHORT, item))
        with self.assertRaises(ValueError):
            read_quota.agy(agy_data(AGY_WEEK))
        with self.assertRaises(ValueError):
            read_quota.agy(dict(agy_data(AGY_WEEK, AGY_SHORT), status="FAIL"))

    def test_claude_host_fragment_uses_original_time(self):
        rates = {key: dict(used_percentage=25, resets_at=1893456000)
                 for key in ("five_hour", "seven_day")}
        sample = {"observed_at": "2029-12-31T20:00:00Z", "rate_limits": rates}
        parsed = read_quota.claude_status(sample)
        self.assertEqual(parsed["observed_at"], sample["observed_at"])
        self.assertEqual(parsed["windows"]["weekly"], {"remaining_pct": 75, "reset_at": RESET})
        del rates["five_hour"]
        with self.assertRaises(ValueError):
            read_quota.claude_status(sample)

    @patch.object(read_quota, "read_codex", return_value=codex_data())
    @patch.object(read_quota.subprocess, "run")
    def test_cli_outputs_only_quota(self, run, read_codex):
        run.return_value.stdout = json.dumps(agy_data(AGY_SHORT, AGY_WEEK))
        for provider in ("codex", "agy"):
            with self.subTest(provider=provider), patch.object(sys, "stdout", io.StringIO()) as out:
                with patch.object(sys, "argv", ["read_quota.py", provider]):
                    read_quota.main()
                result = json.loads(out.getvalue())
                self.assertEqual(set(result), {"provider", "observed_at", "windows"})
                self.assertEqual(result["provider"], provider)
                self.assertIsNotNone(datetime.fromisoformat(result["observed_at"]).utcoffset())
                self.assertEqual(set(result["windows"]), {"short", "weekly"})
                for window in result["windows"].values():
                    self.assertEqual(set(window), {"remaining_pct", "reset_at"})
                self.assertNotIn("omit-me", out.getvalue())
        read_codex.assert_awaited_once()
        self.assertEqual(run.call_args.args[0], ["agy", "usage", "--json"])


if __name__ == "__main__":
    unittest.main()
