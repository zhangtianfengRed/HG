using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

public sealed class ManakaLookFeature : ScriptableRendererFeature
{
    [SerializeField] Shader shader;
    [Range(0,1)] public float outline = 0f;
    [Range(.5f,3)] public float width = 1;
    [Range(.5f,1.5f)] public float contrast = 1.035f;
    [Range(0,2)] public float saturation = 1.04f;
    [Range(0,.6f)] public float vignette = .08f;
    LookPass pass;
    RoomDepthPass roomDepth;
    RoomFadePass roomFade;

    public override void Create()
    {
        pass?.Release();
        roomDepth?.Release();
        roomDepth = new RoomDepthPass();
        roomFade = new RoomFadePass();
        pass = shader && shader.isSupported ? new LookPass(this) : null;
    }

    public override void AddRenderPasses(ScriptableRenderer renderer, ref RenderingData data)
    {
        var camera = data.cameraData;
        // Run independently of grading, including when the inspection view
        // renders to a texture or its outline effect is disabled.
        camera.camera.TryGetComponent<GearLabLook>(out var studio);
        if(studio && studio.isActiveAndEnabled && studio.House?.UseFade==true)
        {
            renderer.EnqueuePass(roomDepth);
            renderer.EnqueuePass(roomFade);
        }
        if (camera.renderType != CameraRenderType.Base ||
            (camera.cameraType != CameraType.Game && camera.cameraType != CameraType.SceneView) ||
            (camera.cameraType == CameraType.Game && (camera.targetTexture != null ||
            (camera.camera.cullingMask & ~(1 << 5)) == 0 || camera.camera.clearFlags == CameraClearFlags.Depth ||
             camera.camera.clearFlags == CameraClearFlags.Nothing))) return;
        // GearLab Day already supplies tone, color and vignette. Never grade the same image twice.
        if(studio && studio.isActiveAndEnabled && outline<=0)return;
        if(pass!=null)renderer.EnqueuePass(pass);
    }

    protected override void Dispose(bool disposing)
    {
        roomDepth?.Release();
        roomDepth = null;
        pass?.Release();
        pass = null;
    }

    // Keep the room's original silhouettes separate from camera depth, which
    // already has the character-shaped cutout when the overlay is drawn.
    sealed class RoomDepthPass : ScriptableRenderPass
    {
        static readonly ShaderTagId Tag = new ShaderTagId("GearRoomDepth");
        FilteringSettings filter = new FilteringSettings(RenderQueueRange.opaque, 1 << 30);
        RTHandle depth;
        public RoomDepthPass(){ renderPassEvent = RenderPassEvent.BeforeRenderingOpaques; }
        public override void OnCameraSetup(CommandBuffer cmd, ref RenderingData data)
        {
            var desc = data.cameraData.cameraTargetDescriptor;
            desc.graphicsFormat = UnityEngine.Experimental.Rendering.GraphicsFormat.None;
            desc.depthBufferBits = 32;
            desc.msaaSamples = 1;
            desc.bindMS = false;
            RenderingUtils.ReAllocateIfNeeded(ref depth, desc, FilterMode.Point, TextureWrapMode.Clamp, name: "_GearRoomDepth");
            ConfigureTarget(depth);
            ConfigureClear(ClearFlag.Depth, Color.clear);
            cmd.SetGlobalTexture("_GearRoomDepth", depth.nameID);
        }
        public override void Execute(ScriptableRenderContext context, ref RenderingData data)
        {
            var drawing = CreateDrawingSettings(Tag, ref data, data.cameraData.defaultOpaqueSortFlags);
            drawing.perObjectData = PerObjectData.None;
            context.DrawRenderers(data.cullResults, ref drawing, ref filter);
        }
        public void Release(){ depth?.Release(); depth = null; }
    }

    // Only the clipped parts of the room have this pass. Draw them over the
    // completed character, including transparent hair, without writing depth.
    sealed class RoomFadePass : ScriptableRenderPass
    {
        static readonly ShaderTagId Tag = new ShaderTagId("GearRoomFade");
        FilteringSettings filter = new FilteringSettings(RenderQueueRange.opaque, 1 << 30);
        public RoomFadePass(){ renderPassEvent = RenderPassEvent.AfterRenderingTransparents; }
        public override void Execute(ScriptableRenderContext context, ref RenderingData data)
        {
            var drawing = CreateDrawingSettings(Tag, ref data, SortingCriteria.CommonTransparent);
            context.DrawRenderers(data.cullResults, ref drawing, ref filter);
        }
    }

    sealed class LookPass : ScriptableRenderPass
    {
        readonly ManakaLookFeature settings;
        readonly Material material;
        RTHandle buffer;
        public LookPass(ManakaLookFeature owner)
        {
            settings = owner;
            material = CoreUtils.CreateEngineMaterial(owner.shader);
            renderPassEvent = RenderPassEvent.BeforeRenderingPostProcessing;
            ConfigureInput(ScriptableRenderPassInput.Color | ScriptableRenderPassInput.Depth | ScriptableRenderPassInput.Normal);
        }

        public override void OnCameraSetup(CommandBuffer cmd, ref RenderingData data)
        {
            var desc = data.cameraData.cameraTargetDescriptor;
            desc.depthBufferBits = 0;
            desc.msaaSamples = 1;
            desc.bindMS = false;
            RenderingUtils.ReAllocateIfNeeded(ref buffer, desc, FilterMode.Bilinear, TextureWrapMode.Clamp, name: "_ManakaLookTemp");
        }

        public override void Execute(ScriptableRenderContext context, ref RenderingData data)
        {
            var source = data.cameraData.renderer.cameraColorTargetHandle;
            var cmd = CommandBufferPool.Get("Manaka Look");
            try
            {
                material.SetVector("_Look", new Vector4(settings.outline, settings.width, settings.contrast, settings.saturation));
                material.SetFloat("_VignetteStrength", settings.vignette);
                Blitter.BlitCameraTexture(cmd, source, buffer, material, 0);
                Blitter.BlitCameraTexture(cmd, buffer, source);
                context.ExecuteCommandBuffer(cmd);
            }
            finally { CommandBufferPool.Release(cmd); }
        }

        public void Release() { buffer?.Release(); buffer = null; CoreUtils.Destroy(material); }
    }
}
