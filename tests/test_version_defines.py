"""Package version gates in the generated editor and player projects."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree

STUBS = Path(__file__).resolve().parents[1] / "scripts" / "offline_unity_compile"
sys.path.insert(0, str(STUBS))
import generate_projects as generator


class VersionDefinesTests(unittest.TestCase):
    def test_minimum_and_exact(self):
        matches = generator.matches_version
        self.assertTrue(matches("1.2.0", "1.2.0"))
        self.assertTrue(matches("1.10.0", "1.2.0"))
        self.assertFalse(matches("1.1.9", "1.2.0"))
        self.assertTrue(matches("1.2.0+build.5", "[1.2.0]"))
        self.assertFalse(matches("1.2.1", "[1.2.0]"))

    def test_interval_endpoints(self):
        for left in "[(":
            for right in "])":
                expr = left + "1.2.0, 2.0.0" + right
                with self.subTest(expr=expr):
                    for version, expected in [("1.1.0", False), ("1.2.0", left == "["),
                                              ("1.9.0", True), ("2.0.0", right == "]"),
                                              ("2.0.1", False)]:
                        self.assertEqual(generator.matches_version(version, expr), expected)
        self.assertTrue(generator.matches_version("1.2.0", "[1.0.0,)"))
        self.assertFalse(generator.matches_version("1.2.0", "(,1.2.0)"))

    def test_prerelease_precedence(self):
        versions = ["1.2.0-1", "1.2.0-pre", "1.2.0-pre.1", "1.2.0-pre.10",
                    "1.2.0-pre.beta", "1.2.0"]
        for i, version in enumerate(versions):
            for j, minimum in enumerate(versions):
                with self.subTest(version=version, minimum=minimum):
                    self.assertEqual(generator.matches_version(version, minimum), i >= j)

    def test_unknown_versions_and_invalid_expressions(self):
        for expr in [None, 1, "bad", "[1.0.0", "(1.0.0)", "(,)", "[bad,2.0.0)", "1.0.0-01"]:
            self.assertFalse(generator.matches_version("1.0.0", expr))
        for version in ["file:../local", "https://example.org/pkg.git", None, "01.0.0"]:
            self.assertFalse(generator.matches_version(version, "1.0.0"))
            self.assertTrue(generator.matches_version(version, ""))

    def test_generated_symbols_in_both_passes(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            assets = root / "Assets"
            assets.mkdir()
            (root / "Packages").mkdir()
            (root / "Packages" / "manifest.json").write_text(json.dumps({
                "dependencies": {"example": "1.2.0-pre.2", "local": "file:../local"}
            }))
            rules = [
                ("example", "[1.2.0-pre.1,1.2.0)", "IN_RANGE"),
                ("example", "1.2.0", "TOO_EARLY"),
                ("missing", "", "ABSENT"),
                ("local", "", "LOCAL_PRESENT"),
                ("local", "1.0.0", "UNKNOWN_VERSION"),
            ]
            (assets / "Game.asmdef").write_text(json.dumps({
                "name": "Game",
                "versionDefines": [{"name": n, "expression": e, "define": d} for n, e, d in rules],
            }))
            (assets / "Game.cs").write_text("class Game {}")
            out = root / "out"
            subprocess.run([sys.executable, STUBS / "generate_projects.py", "--project", root,
                            "--cache", root / "cache", "--out", out, "--stubs", STUBS], check=True)
            for target in ("editor", "player"):
                game = ElementTree.parse(out / target / "proj/Game/Game.csproj")
                symbols = set(game.findtext(".//DefineConstants").split(";"))
                self.assertEqual(symbols & {d for _, _, d in rules}, {"IN_RANGE", "LOCAL_PRESENT"})
