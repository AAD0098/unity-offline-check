// Stand-ins for the few Universal Render Pipeline types the game's C# touches.
// URP is a package Unity downloads, so it is not in the GameCI image and the offline compile has no
// real copy. Only what the game uses is here. If the compile reports a missing member of a URP type,
// add it here with the same signature as URP 17.3.0 (the compile prints this hint too).
using UnityEngine.Rendering;

namespace UnityEngine.Rendering.Universal
{
    public class UniversalRenderPipelineAsset : RenderPipelineAsset
    {
        public bool supportsHDR { get; set; }
        public int msaaSampleCount { get; set; }
        protected override RenderPipeline CreatePipeline() { return null; }
    }
}

// ---- The view model's renderer feature (B-128): URP 17.3.0 and SRP Core 17.3.0 render graph members it uses. ----
// Signatures copied from the 17.3.0 sources that ship in the editor (Editor/Data/Resources/PackageManager/BuiltInPackages).
// The real Core types live in Unity.RenderPipelines.Core.Runtime; for a compile check one stub file is enough.
namespace UnityEngine.Rendering
{
    public abstract class ContextItem
    {
        public abstract void Reset();
    }

    public class ContextContainer : System.IDisposable
    {
        public T Get<T>() where T : ContextItem, new() { return null; }
        public void Dispose() { }
    }

    public class ProfilingSampler
    {
        public ProfilingSampler(string name) { }
    }

    public class RasterCommandBuffer
    {
        public void DrawRendererList(UnityEngine.Rendering.RendererList rendererList) { }
        public void SetGlobalMatrix(int nameID, Matrix4x4 value) { }
        public void SetKeyword(in UnityEngine.Rendering.GlobalKeyword keyword, bool value) { }
    }
}

namespace UnityEngine.Rendering.RenderGraphModule
{
    [System.Flags]
    public enum AccessFlags { None = 0, Read = 1, Write = 2, ReadWrite = Read | Write, Discard = 4, WriteAll = Write | Discard }

    public enum TextureUVOrigin { BottomLeft, TopLeft }

    public readonly struct TextureHandle
    {
        public bool IsValid() { return false; }
    }

    public struct RendererListHandle
    {
        public bool IsValid() { return false; }
        public static implicit operator UnityEngine.Rendering.RendererList(RendererListHandle rendererList) => default;
    }

    public delegate void BaseRenderFunc<PassData, ContextType>(PassData data, ContextType renderGraphContext) where PassData : class, new();

    public struct RasterGraphContext
    {
        public RasterCommandBuffer cmd;
        public TextureUVOrigin GetTextureUVOrigin(in TextureHandle textureHandle) { return TextureUVOrigin.BottomLeft; }
    }

    public interface IBaseRenderGraphBuilder : System.IDisposable
    {
        public void UseTexture(in TextureHandle input, AccessFlags flags = AccessFlags.Read);
        public void UseRendererList(in RendererListHandle input);
        public void AllowPassCulling(bool value);
        public void AllowGlobalStateModification(bool value);
    }

    public interface IRasterRenderGraphBuilder : IBaseRenderGraphBuilder
    {
        void SetRenderAttachment(TextureHandle tex, int index, AccessFlags flags = AccessFlags.Write);
        void SetRenderAttachmentDepth(TextureHandle tex, AccessFlags flags = AccessFlags.Write);
        public void SetRenderFunc<PassData>(BaseRenderFunc<PassData, RasterGraphContext> renderFunc) where PassData : class, new();
    }

    public class RenderGraph
    {
        public RendererListHandle CreateRendererList(in UnityEngine.Rendering.RendererListParams desc) { return default; }
        public IRasterRenderGraphBuilder AddRasterRenderPass<PassData>(string passName, out PassData passData, ProfilingSampler sampler,
            [System.Runtime.CompilerServices.CallerFilePath] string file = "",
            [System.Runtime.CompilerServices.CallerLineNumber] int line = 0) where PassData : class, new()
        { passData = null; return null; }
    }
}

namespace UnityEngine.Rendering.Universal
{
    using System.Collections.Generic;
    using UnityEngine.Rendering.RenderGraphModule;

    public enum RenderPassEvent
    {
        BeforeRendering = 0, BeforeRenderingShadows = 50, AfterRenderingShadows = 100, BeforeRenderingPrePasses = 150,
        AfterRenderingPrePasses = 200, BeforeRenderingGbuffer = 210, AfterRenderingGbuffer = 220,
        BeforeRenderingDeferredLights = 230, AfterRenderingDeferredLights = 240, BeforeRenderingOpaques = 250,
        AfterRenderingOpaques = 300, BeforeRenderingSkybox = 350, AfterRenderingSkybox = 400,
        BeforeRenderingTransparents = 450, AfterRenderingTransparents = 500, BeforeRenderingPostProcessing = 550,
        AfterRenderingPostProcessing = 600, AfterRendering = 1000,
    }

    [System.AttributeUsage(System.AttributeTargets.Class)]
    public class DisallowMultipleRendererFeature : System.Attribute
    {
        public DisallowMultipleRendererFeature(string customTitle = null) { }
    }

    public partial struct CameraData
    {
        public ref Camera camera => throw new System.NotImplementedException();
    }

    public struct RenderingData
    {
        public CameraData cameraData;
    }

    public class UniversalCameraData : ContextItem
    {
        public Camera camera;
        public SortingCriteria defaultOpaqueSortFlags;
        public Matrix4x4 GetViewMatrix(int viewIndex = 0) { return default; }
        public Matrix4x4 GetProjectionMatrix(int viewIndex = 0) { return default; }
        public override void Reset() { }
    }

    public class UniversalRenderingData : ContextItem
    {
        public CullingResults cullResults;
        public override void Reset() { }
    }

    public class UniversalLightData : ContextItem
    {
        public override void Reset() { }
    }

    public abstract class UniversalResourceDataBase : ContextItem { }

    public class UniversalResourceData : UniversalResourceDataBase
    {
        public TextureHandle activeColorTexture { get; set; }
        public TextureHandle activeDepthTexture { get; set; }
        public TextureHandle mainShadowsTexture { get; set; }
        public TextureHandle additionalShadowsTexture { get; set; }
        public TextureHandle ssaoTexture { get; set; }
        public override void Reset() { }
    }

    public static class ShaderKeywordStrings
    {
        public const string ScreenSpaceOcclusion = "_SCREEN_SPACE_OCCLUSION";
    }

    public abstract partial class ScriptableRenderPass
    {
        public RenderPassEvent renderPassEvent { get; set; }
        protected internal ProfilingSampler profilingSampler { get; set; }
        public virtual void RecordRenderGraph(RenderGraph renderGraph, ContextContainer frameData) { }
    }

    public abstract partial class ScriptableRenderer
    {
        public void EnqueuePass(ScriptableRenderPass pass) { }
    }

    public abstract class ScriptableRendererFeature : ScriptableObject, System.IDisposable
    {
        public abstract void Create();
        public abstract void AddRenderPasses(ScriptableRenderer renderer, ref RenderingData renderingData);
        public bool isActive => true;
        public void SetActive(bool active) { }
        public void Dispose() { }
    }

    public abstract class ScriptableRendererData : ScriptableObject
    {
        public List<ScriptableRendererFeature> rendererFeatures => null;
        public bool TryGetRendererFeature<T>(out T rendererFeature) where T : ScriptableRendererFeature { rendererFeature = null; return false; }
        public new void SetDirty() { }
    }

    public partial class UniversalRendererData : ScriptableRendererData
    {
        public LayerMask opaqueLayerMask { get; set; }
        public LayerMask transparentLayerMask { get; set; }
    }

    public static class RenderingUtils
    {
        public static DrawingSettings CreateDrawingSettings(List<ShaderTagId> shaderTagIdList, UniversalRenderingData renderingData,
            UniversalCameraData cameraData, UniversalLightData lightData, SortingCriteria sortingCriteria) { return default; }
        public static void SetViewAndProjectionMatrices(RasterCommandBuffer cmd, Matrix4x4 viewMatrix, Matrix4x4 projectionMatrix, bool setInverseMatrices) { }
    }
}
