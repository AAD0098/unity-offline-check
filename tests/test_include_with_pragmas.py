"""Exercise pragma-aware include expansion without a shader compiler."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import offline_shader_compile as shader


class IncludePragmasTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.source = self.root / "Example.shader"
        self.headers = self.root / "Headers"
        self.headers.mkdir()

    def test_nested_keywords_and_line_restoration(self):
        outer = self.headers / "Outer.hlsl"
        inner = self.headers / "Inner.hlsl"
        plain = self.headers / "Plain.hlsl"
        inner.write_text("#pragma shader_feature_local _DETAIL\nfloat detail;", encoding="utf-8")
        plain.write_text("#pragma multi_compile _ IGNORED\nfloat plain;", encoding="utf-8")
        outer.write_text('#pragma once\n#include_with_pragmas "Inner.hlsl"\n'
                         'float outer;\n#include "Plain.hlsl"', encoding="utf-8")
        self.source.write_text("""Shader "Example" {
HLSLINCLUDE
    # include_with_pragmas "Outer.hlsl"
float shared;
ENDHLSL
Pass {
HLSLPROGRAM
#pragma fragment frag
#pragma multi_compile _ FOG
ENDHLSL
}
}""", encoding="utf-8")
        dirs = [self.headers]
        self.assertEqual(shader.transitive_includes(self.source, dirs), {outer, inner, plain})
        jobs = shader.shader_jobs(self.source, dirs)
        self.assertEqual([job.keywords for job in jobs], [(), ("FOG", "_DETAIL")])
        unit = jobs[0].unit_text
        self.assertIn("#pragma once", unit)
        self.assertIn("float plain;", unit)
        self.assertNotIn("#pragma shader_feature", unit)
        self.assertIn(shader.line_directive(1, inner) + "\nfloat detail;", unit)
        self.assertIn(shader.line_directive(3, outer) + "float outer;", unit)
        self.assertIn(shader.line_directive(4, self.source) + "float shared;", unit)

    def test_program_order_and_isolation(self):
        (self.root / "Options.hlsl").write_text(
            "#pragma target 4.0\n#pragma multi_compile _ EXTRA", encoding="utf-8")
        self.source.write_text("""Shader "Example" {
HLSLPROGRAM
#pragma fragment first
#include_with_pragmas "Options.hlsl"
#pragma target 4.5
ENDHLSL
HLSLPROGRAM
#pragma fragment second
#include "Options.hlsl"
ENDHLSL
}""", encoding="utf-8")
        jobs = shader.shader_jobs(self.source, [])
        self.assertEqual([(j.entry, j.target, j.keywords) for j in jobs],
                         [("first", 45, ()), ("first", 45, ("EXTRA",)), ("second", 35, ())])

    def test_missing_include_and_depth_guard(self):
        directive = '#include_with_pragmas "Loop.hlsl"'
        self.assertIn(directive, shader.expand(directive, self.source, 8, []))
        (self.root / "Loop.hlsl").write_text(directive, encoding="utf-8")
        with self.assertRaisesRegex(shader.ShaderError, "nest more than 32"):
            shader.expand(directive, self.source, 8, [])
