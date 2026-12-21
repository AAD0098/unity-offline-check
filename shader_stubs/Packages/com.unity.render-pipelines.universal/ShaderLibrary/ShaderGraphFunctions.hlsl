// Offline URP Shader Graph scene samples. Preserve the call signatures
// for type checking without requiring camera textures or a renderer.
#ifndef UNITY_GRAPHFUNCTIONS_LW_INCLUDED
#define UNITY_GRAPHFUNCTIONS_LW_INCLUDED

float shadergraph_LWSampleSceneDepth(float2 uv) { return 1.0; }
float3 shadergraph_LWSampleSceneColor(float2 uv) { return float3(0.0, 0.0, 0.0); }
float3 shadergraph_LWSampleSceneNormals(float2 uv) { return float3(0.0, 0.0, 1.0); }

#define SHADERGRAPH_SAMPLE_SCENE_DEPTH(uv) shadergraph_LWSampleSceneDepth(uv)
#define SHADERGRAPH_SAMPLE_SCENE_COLOR(uv) shadergraph_LWSampleSceneColor(uv)
#define SHADERGRAPH_SAMPLE_SCENE_NORMAL(uv) shadergraph_LWSampleSceneNormals(uv)

#endif // UNITY_GRAPHFUNCTIONS_LW_INCLUDED
