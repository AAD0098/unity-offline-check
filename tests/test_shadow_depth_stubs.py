"""Exercise the URP shadow and camera depth includes in the same pass."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import offline_shader_compile as shader

LIB = "Packages/com.unity.render-pipelines.universal/ShaderLibrary"
SOURCE = f"""Shader "Tests/ShadowDepth"
{{
    SubShader
    {{
        Pass
        {{
            HLSLPROGRAM
            #pragma fragment frag
            #include "{LIB}/Shadows.hlsl"
            #include "{LIB}/DeclareDepthTexture.hlsl"
            #include "{LIB}/DeclareNormalsTexture.hlsl"

            float4 frag(float4 pos : SV_POSITION, float2 uv : TEXCOORD0) : SV_Target
            {{
                VertexPositionInputs vertex = GetVertexPositionInputs(float3(uv, 0.0));
                half visibility = MainLightRealtimeShadow(GetShadowCoord(vertex));
                float depth = SampleSceneDepth(uv);
                float raw = LoadSceneDepth(uint2(pos.xy));
                return float4(depth, raw, visibility, SampleSceneNormals(uv).z);
            }}
            ENDHLSL
        }}
    }}
}}
"""


class ShadowDepthTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.project = Path(folder.name)
        self.path = self.project / "Assets" / "ShadowDepth.shader"
        self.path.parent.mkdir()
        self.path.write_text(SOURCE)

    def test_resolved_pass(self):
        roots = shader.include_roots(self.project)
        includes = shader.transitive_includes(self.path, [self.path.parent, *roots])
        for name in ("Shadows.hlsl", "DeclareDepthTexture.hlsl", "Core.hlsl"):
            self.assertIn((shader.STUBS / LIB / name).resolve(), includes)

        unit = shader.shader_jobs(self.path, roots)[0].unit_text
        for signature in ("float4 GetShadowCoord(VertexPositionInputs",
                          "half MainLightRealtimeShadow(float4",
                          "float SampleSceneDepth(float2", "float LoadSceneDepth(uint2"):
            self.assertIn(signature, unit)

    def test_compile_with_shared_samplers(self):
        if shader.find_compiler()[0] is None:
            self.skipTest("requires dxc or fxc")
        self.assertEqual(shader.main(["--project", str(self.project)]), 0)
