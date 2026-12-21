import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/unity_meta.py"


class DeleteOrphansTest(unittest.TestCase):
    def test_only_true_orphans_are_removed_on_request(self):
        with tempfile.TemporaryDirectory() as tmp:
            assets = Path(tmp) / "Assets"
            assets.mkdir()
            for name in ("Keep", "Keep.meta", "Hero", "hero.meta", "Gone.meta", "Skip.meta"):
                (assets / name).write_text("preserve", encoding="utf-8")
            cmd = [sys.executable, SCRIPT, "--assets", assets, "--ignore", "Skip.meta"]
            subprocess.run(cmd, capture_output=True)
            self.assertTrue((assets / "Gone.meta").exists())
            result = subprocess.run(cmd + ["--delete-orphans", "--json", "--fix"],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 1, result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual(report["removed"], ["Assets/Gone.meta"])
            self.assertEqual(report["orphans"], ["Assets/hero.meta"])
            self.assertFalse((assets / "Gone.meta").exists())
            for name in ("Keep.meta", "hero.meta", "Skip.meta"):
                self.assertEqual((assets / name).read_text(), "preserve")

    def test_reports_removal_and_success(self):
        with tempfile.TemporaryDirectory() as tmp:
            assets = Path(tmp) / "Assets"
            assets.mkdir()
            (assets / "Gone.meta").touch()
            result = subprocess.run([sys.executable, SCRIPT, "--assets", assets, "--delete-orphans"],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("removed Assets/Gone.meta", result.stdout)
