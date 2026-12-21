"""Check the URP Shader Graph include in an otherwise empty project."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import offline_shader_compile as shader

HEADER = "Packages/com.unity.render-pipelines.universal/ShaderLibrary/ShaderGraphFunctions.hlsl"

SOURCE = f"""Shader "Tests/SceneSamples" {{
    SubShader {{
        Pass {{
            HLSLPROGRAM
            #pragma fragment frag
            #include "{HEADER}"

            float4 frag(float2 uv : TEXCOORD0) : SV_Target {{
                float3 color = SHADERGRAPH_SAMPLE_SCENE_COLOR(uv);
                float3 normal = SHADERGRAPH_SAMPLE_SCENE_NORMAL(uv);
                return float4(color * normal, SHADERGRAPH_SAMPLE_SCENE_DEPTH(uv));
            }}
            ENDHLSL
        }}
    }}
}}
"""


class ShaderGraphFunctionsTest(unittest.TestCase):
    def test_scene_samples_include(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            path = project / "Assets" / "SceneSamples.shader"
            path.parent.mkdir()
            path.write_text(SOURCE)
            roots = shader.include_roots(project)
            expected = (shader.STUBS / HEADER).resolve()
            self.assertEqual(shader.resolve_include(HEADER, path, roots), expected)
            self.assertIn(expected, shader.transitive_includes(path, [path.parent, *roots]))

            jobs = shader.shader_jobs(path, roots)
            self.assertTrue(jobs)
            for sample in ("COLOR", "NORMAL", "DEPTH"):
                self.assertIn(f"#define SHADERGRAPH_SAMPLE_SCENE_{sample}(", jobs[0].unit_text)
