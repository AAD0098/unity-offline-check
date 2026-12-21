// Offline URP shadow helpers. Keep the call types but assume fully lit
// geometry because the offline check has no shadow atlas.
#ifndef UNIVERSAL_SHADOWS_INCLUDED
#define UNIVERSAL_SHADOWS_INCLUDED

#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

float4 TransformWorldToShadowCoord(float3 positionWS) { return float4(positionWS, 1.0); }
float4 GetShadowCoord(VertexPositionInputs vertexInput)
{
    return TransformWorldToShadowCoord(vertexInput.positionWS);
}

float3 ApplyShadowBias(float3 positionWS, float3 normalWS, float3 lightDirection) { return positionWS; }
float4 ApplyShadowClamping(float4 positionCS) { return positionCS; }

half MainLightRealtimeShadow(float4 shadowCoord) { return 1.0; }
half AdditionalLightRealtimeShadow(int lightIndex, float3 positionWS, half3 lightDirection) { return 1.0; }
half GetMainLightShadowFade(float3 positionWS) { return 0.0; }
half GetAdditionalLightShadowFade(float3 positionWS) { return 0.0; }

#endif // UNIVERSAL_SHADOWS_INCLUDED
