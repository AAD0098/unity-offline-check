import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

GENERATOR = Path(__file__).resolve().parents[1] / "scripts/offline_unity_compile/generate_projects.py"


class DuplicateAssemblyTest(unittest.TestCase):
    def test_conflict_reports_both_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            files = [root / "Assets" / folder / "Sample.asmdef" for folder in ("One", "Two")]
            for path in files:
                path.parent.mkdir(parents=True)
                path.write_text(json.dumps({"name": "Sample.Core"}), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, GENERATOR, "--project", root, "--cache", root / "cache",
                 "--out", root / "out", "--stubs", root / "stubs"],
                capture_output=True, text=True,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("error: duplicate assembly name 'Sample.Core'", result.stderr)
            for path in files:
                self.assertIn(str(path), result.stderr)
