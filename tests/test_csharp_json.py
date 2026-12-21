"""Exercise the C# wrapper without Docker, Unity, or a .NET installation."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(shutil.which("bash") and os.name == "posix", "requires Bash")
class CSharpJsonTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "Assets").mkdir()
        (self.root / ".complete").touch()
        scripts = self.root / "scripts"
        generator = scripts / "offline_unity_compile" / "generate_projects.py"
        generator.parent.mkdir(parents=True)
        shutil.copy(ROOT / "unity-offline-check", self.root)
        compiler = scripts / "offline_unity_compile.sh"
        shutil.copy(ROOT / "scripts" / compiler.name, compiler)
        compiler.chmod(0o755)
        generator.write_text(
            """import json, sys
from pathlib import Path
out = Path(sys.argv[sys.argv.index("--out") + 1])
print("generator note")
passes = [{"name": "editor", "project_assemblies": ["Game", "Tests"]},
          {"name": "player", "project_assemblies": ["Game"]}]
(out / "summary.json").write_text(json.dumps({"passes": passes}))
"""
        )
        dotnet = self.root / "dotnet"
        dotnet.write_text(
            """#!/bin/sh
echo "build note"
case "$2" in
  */player/*)
    if [ "$FAIL_BUILD" = 1 ]; then
      echo 'Game.cs(1,2): error CS1001: expected "name" [Game.csproj]'
      echo 'Game.cs(1,2): error CS1001: expected "name" [Other.csproj]'
      exit 1
    fi ;;
esac
"""
        )
        dotnet.chmod(0o755)

    def compile(self, *flags, fail=False):
        return subprocess.run(
            ["bash", "unity-offline-check", "csharp", "--cache", str(self.root),
             "--image-tag", "test-tag", *flags],
            cwd=self.root, capture_output=True, text=True,
            env={**os.environ, "PATH": f"{self.root}:{os.environ['PATH']}",
                 "TMPDIR": str(self.root), "FAIL_BUILD": str(int(fail))},
        )

    def test_clean_build(self):
        result = self.compile("--json", "--verbose", "--keep")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), {
            "status": "passed", "image_tag": "test-tag",
            "passes": {"editor": {"assemblies": 2, "errors": []},
                       "player": {"assemblies": 1, "errors": []}},
        })
        self.assertIn("build note", result.stderr)
        self.assertIn("Generated projects kept", result.stderr)

    def test_errors_stay_with_their_pass(self):
        result = self.compile("--json", "--quiet", fail=True)
        self.assertEqual(result.returncode, 1, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["status"], "failed")
        self.assertEqual(report["passes"]["editor"]["errors"], [])
        self.assertEqual(report["passes"]["player"]["errors"],
                         ['Game.cs(1,2): error CS1001: expected "name"'])

    def test_plain_output_is_still_the_default(self):
        result = self.compile("--quiet")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(result.stdout.startswith("RESULT: PASS"))
