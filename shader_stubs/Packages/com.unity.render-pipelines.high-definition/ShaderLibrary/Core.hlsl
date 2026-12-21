// Starter HDRP declarations for offline type checking. The existing Core
// stub supplies the common precision, texture, buffer and transform macros.
#ifndef OFFLINE_HDRP_CORE_INCLUDED
#define OFFLINE_HDRP_CORE_INCLUDED

#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

float4 _ScreenSize;
float4 _RTHandleScale;

// Assume camera-relative rendering for the offline pass.
float3 GetAbsolutePositionWS(float3 positionRWS) { return positionRWS + _WorldSpaceCameraPos; }
float3 GetCameraRelativePositionWS(float3 positionWS) { return positionWS - _WorldSpaceCameraPos; }

struct PositionInputs
{
    float3 positionWS;
    float2 positionNDC;
    uint2 positionSS;
    uint2 tileCoord;
    float deviceDepth;
    float linearDepth;
};

PositionInputs GetPositionInput(float2 positionSS, float2 invScreenSize)
{
    PositionInputs result = (PositionInputs)0;
    result.positionSS = uint2(positionSS);
    result.positionNDC = positionSS * invScreenSize;
    return result;
}

PositionInputs GetPositionInput(float2 positionSS, float2 invScreenSize, float3 positionWS)
{
    PositionInputs result = GetPositionInput(positionSS, invScreenSize);
    result.positionWS = positionWS;
    return result;
}

#endif // OFFLINE_HDRP_CORE_INCLUDED
