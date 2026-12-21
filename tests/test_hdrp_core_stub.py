"""Check the HDRP Core include with a small screen-space shader."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import offline_shader_compile as shader

CORE = "Packages/com.unity.render-pipelines.high-definition/ShaderLibrary/Core.hlsl"
SOURCE = f"""Shader "Tests/HDRPCore"
{{
    SubShader
    {{
        Tags {{ "RenderPipeline" = "HDRenderPipeline" }}
        Pass
        {{
            HLSLPROGRAM
            #pragma fragment frag
            #include "{CORE}"

            TEXTURE2D(_ColorMap);
            SAMPLER(sampler_ColorMap);

            float4 frag(float4 pos : SV_POSITION, float3 world : TEXCOORD0) : SV_Target
            {{
                float3 relative = GetCameraRelativePositionWS(world);
                PositionInputs input = GetPositionInput(pos.xy, _ScreenSize.zw, relative);
                float2 uv = input.positionNDC * _RTHandleScale.xy;
                real3 color = SAMPLE_TEXTURE2D(_ColorMap, sampler_ColorMap, uv).rgb;
                return float4(color, GetAbsolutePositionWS(input.positionWS).y);
            }}
            ENDHLSL
        }}
    }}
}}
"""


class HdrpCoreTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.project = Path(folder.name)
        self.path = self.project / "Assets" / "Screen.shader"
        self.path.parent.mkdir()
        self.path.write_text(SOURCE)

    def test_core_expands_in_fragment(self):
        roots = shader.include_roots(self.project)
        self.assertEqual(shader.resolve_include(CORE, self.path, roots),
                         (shader.STUBS / CORE).resolve())
        unit = shader.shader_jobs(self.path, roots)[0].unit_text
        for declaration in ("#define SAMPLE_TEXTURE2D(", "#define real3 ",
                            "struct PositionInputs", "PositionInputs GetPositionInput(",
                            "float3 GetCameraRelativePositionWS(", "float3 GetAbsolutePositionWS("):
            self.assertIn(declaration, unit)

    def test_compile_fragment(self):
        if shader.find_compiler()[0] is None:
            self.skipTest("requires dxc or fxc")
        self.assertEqual(shader.main(["--project", str(self.project)]), 0)
