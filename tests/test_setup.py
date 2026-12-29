"""Private drafts only, using a synthetic host."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/one-for-all/scripts/setup.py"


class SetupTests(unittest.TestCase):
    def render(self, *args):
        return subprocess.run([sys.executable, "-IB", str(SCRIPT), *args], capture_output=True, text=True)

    def test_repeat_setup_preserves_identity_and_updates_floor(self):
        tasks = {}
        for reserve in ("30", "65"):
            result = self.render("--provider", "codex", "--reserve", reserve)
            self.assertEqual(result.returncode, 0)
            task = json.loads(result.stdout)
            tasks[task["name"]] = task
        self.assertEqual(len(tasks), 1)
        self.assertEqual(task["every_hours"], 4)
        for text in ["codex", "65%", "draft_one", "Draft only", "AwakeMesh"]:
            self.assertIn(text, task["prompt"])

    def test_no_unspecified_floor_or_invalid_provider(self):
        for options in [[], ["--reserve", "-1"], ["--reserve", "101"], ["--reserve", "nan"],
                        ["--reserve", "30", "--every", "0"]]:
            self.assertNotEqual(self.render("--provider", "codex", *options).returncode, 0)
        self.assertNotEqual(self.render("--provider", "unknown", "--reserve", "30").returncode, 0)
