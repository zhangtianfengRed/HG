using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace AkilliMum.Standard.Mirror {
// Recovered AkilliMum Standard Mirror manager. Original pipeline rendered planar reflection cameras into render
// textures and pushed them onto materials using shader 'AkilliMum/Standard/Mirror/Complex' via _ReflectionTex
// (native RendererManager.UpdateMaterials 0x180604a40, GetNormal 0x180604780, SetReflectiveObjects 0x180603920).
// This implementation keeps all scene-serialized fields and performs real planar reflection with an oblique
// near-plane reflection camera and _ReflectionTex material instances.
public class MirrorManager : MonoBehaviour {
    public bool IsDebug;
    public bool IsEnabled = true;
    public string Name;
    public bool IsMirrorInMirror;
    public string MirrorInMirrorId;
    public bool TurnOffOcclusion;
    public int Platform;
    public bool ForceMultiPass;
    public int WorkingType = 1;
    public bool ClearBackGround = true;
    public Color ClearColor = new Color(0f, 0f, 0f, 0f);
    public int UpVector = 2;
    public int CameraLODLevel;
    public bool UseClipping;
    public int ClippingPercentage = 20;
    public int ClipUV = 99;
    public int ClipEye;
    public bool HDR = true;
    public float FOV;
    public int MSAALevel = 2;
    public bool RenderPostProcessing;
    public bool RequiresDepthTexture;
    public bool RequiresOpaqueTexture;
    public FilterMode FilterMode = FilterMode.Bilinear;
    public bool MipMapping;
    public bool DisablePixelLights;
    public bool Shadow;
    public bool Cull;
    public float CullDistance;
    public int RenderTextureSize = 1;
    public double ManualSize = 256;
    public float ClipPlaneOffset = 0.02f;
    public LayerMask ReflectLayers = ~0;
    public List<GameObject> ReflectiveObjects = new List<GameObject>();
    public bool DrawAlways;
    public GameObject FakeCamera;
    public bool EnableDepth;
    public bool EnableDepthBlur;
    public Shader DepthBlurShader;
    public Material DepthBlurMaterial;
    public float DepthBlurCutoff = 0.8f;
    public int DepthBlurIterations = 3;
    public float DepthBlurSurfacePower = 1f;
    public int DepthBlurHorizontalMultiplier = 1;
    public int DepthBlurVerticalMultiplier = 1;
    public List<Shader> CustomShaders = new List<Shader>();
    public UnityEngine.UI.RawImage UIImage;
    public UnityEngine.UI.RawImage UIImageDepth;
    public Camera _camera;
    public Camera _cameraAttached;

    class MirrorState {
        public Renderer renderer;
        public GameObject planeObject;
        public RenderTexture texture;
        public int width;
        public int height;
    }

    class MirrorPreRenderRelay : MonoBehaviour {
        public MirrorManager owner;
        void OnPreRender() {
            if(owner && owner.IsEnabled && owner.enabled && Camera.current) owner.RenderFromCamera(Camera.current, false);
        }
    }

    readonly List<MirrorState> states = new List<MirrorState>();
    readonly List<MirrorPreRenderRelay> relays = new List<MirrorPreRenderRelay>();
    Camera reflectionCamera;
    bool isRendering;
    bool initialized;

    public int MirrorCount => states.Count;
    public RenderTexture FirstReflectionTexture => states.Count > 0 ? states[0].texture : null;
    public Camera ReflectionCamera => reflectionCamera;
    public int RenderedFrames {get; private set;}
    public Vector3 LastMirrorNormal {get; private set;}
    public Vector3 LastMirrorPosition {get; private set;}
    public int ActiveTargetCount => states.Count;

    ScriptableRenderContext? reflectionContext;
    void BeforeUrpCamera(ScriptableRenderContext context, Camera cam) {
        if(!(GraphicsSettings.currentRenderPipeline is UniversalRenderPipelineAsset) ||
            isRendering || !cam || cam.cameraType!=CameraType.Game || cam.targetTexture || cam==reflectionCamera) return;
        reflectionContext=context;
        try { RenderFromCamera(cam,false); }
        finally { reflectionContext=null; }
    }
    void OnEnable() {
        RenderPipelineManager.beginCameraRendering+=BeforeUrpCamera;
        IsEnabled = true;
        initialized = false;
    }

    void OnDisable() {
        RenderPipelineManager.beginCameraRendering-=BeforeUrpCamera;
        CleanupRuntime();
    }

    void OnDestroy() {
        CleanupRuntime();
    }

    public void SetEnabled(bool enabled) {
        IsEnabled = enabled;
    }

    float nextRelayRefresh;

    void LateUpdate() {
        if(!IsEnabled || isRendering) return;
        EnsureInitialized();
        if(Time.unscaledTime >= nextRelayRefresh) {
            nextRelayRefresh = Time.unscaledTime + 1.5f;
            if(!GraphicsSettings.currentRenderPipeline) EnsureCameraRelays();
        }
    }

    void OnPreRender() {
        if(!IsEnabled || isRendering) return;
        RenderFromCamera(Camera.current ? Camera.current : (_cameraAttached ? _cameraAttached : _camera), false);
    }

    // Hooks every active camera so planar reflection is rendered from the viewpoint of whichever camera
    // actually draws the mirror (needed because _ReflectionTex is sampled in screen space, and the game
    // switches between main / TP / mirror cameras).
    void EnsureCameraRelays() {
        relays.RemoveAll(r => !r);
        foreach(var cam in FindObjectsOfType<Camera>()) {
            if(!cam || cam == reflectionCamera || !cam.enabled) continue;
            if(cam.gameObject == reflectionCamera.gameObject) continue;
            if(relays.Exists(r => r.gameObject == cam.gameObject)) continue;
            var relay = cam.GetComponent<MirrorPreRenderRelay>();
            if(!relay) relay = cam.gameObject.AddComponent<MirrorPreRenderRelay>();
            relay.hideFlags = HideFlags.HideAndDontSave;
            relay.owner = this;
            relays.Add(relay);
        }
    }

    public void EnsureInitialized() {
        if(initialized && reflectionCamera && states.Count > 0) return;
        CleanupStatesOnly();
        if(!_camera) _camera = GetComponent<Camera>();
        if(!_cameraAttached) _cameraAttached = _camera ? _camera : (Camera.main ? Camera.main : GetComponentInParent<Camera>());
        if(!_camera) _camera = _cameraAttached;

        if(!reflectionCamera) {
            var go = new GameObject((Name.Length > 0 ? Name : gameObject.name) + "_ReflectionCamera");
            go.hideFlags = HideFlags.HideAndDontSave;
            go.transform.SetParent(null, false);
            reflectionCamera = go.AddComponent<Camera>();
            reflectionCamera.enabled = false;
            reflectionCamera.useOcclusionCulling = false;
        }

        var renderers = new List<Renderer>();
        if(ReflectiveObjects != null) {
            foreach(var go in ReflectiveObjects) {
                if(!go) continue;
                AddRenderers(go, renderers);
            }
        }
        foreach(var sc in FindObjectsOfType<ExposureUnnoticed2.Scripts.InGame.StageController>()) {
            if(sc.mirrors == null) continue;
            foreach(var go in sc.mirrors) if(go) AddRenderers(go, renderers);
        }
        // RendererManager.SetReflectiveObjects also selects materials with shader 'AkilliMum/Standard/Mirror/Complex'.
        foreach(var r in FindObjectsOfType<Renderer>()) {
            if(!r) continue;
            foreach(var m in r.sharedMaterials) {
                if(m && m.shader && m.shader.name == "AkilliMum/Standard/Mirror/Complex") {
                    if(!renderers.Contains(r)) renderers.Add(r);
                    break;
                }
            }
        }

        foreach(var r in renderers) {
            if(!r || states.Exists(s => s.renderer == r)) continue;
            int w = Mathf.Max(256, Screen.width > 0 ? Screen.width / 2 : 512);
            int h = _camera && _camera.aspect > 0.01f ? Mathf.Max(128, Mathf.RoundToInt(w / _camera.aspect)) : Mathf.Max(256, w / 2);
            if(RenderTextureSize == 0 && ManualSize > 0) {
                int ms = Mathf.Clamp((int)ManualSize, 64, 2048);
                w = ms; h = Mathf.Max(64, Mathf.RoundToInt(ms * (_camera && _camera.aspect > 0.01f ? 1f / _camera.aspect : 0.5625f)));
            }
            var desc = new RenderTextureDescriptor(w, h, HDR && SystemInfo.SupportsRenderTextureFormat(RenderTextureFormat.ARGBHalf) ? RenderTextureFormat.ARGBHalf : RenderTextureFormat.Default, 24) {
                msaaSamples = MSAALevel >= 8 ? 8 : (MSAALevel >= 4 ? 4 : (MSAALevel >= 2 ? 2 : 1)),
                useMipMap = MipMapping,
                mipCount = MipMapping ? -1 : 1,
                sRGB = true
            };
            var rt = new RenderTexture(desc) {name = gameObject.name + "_MirrorReflectionRT", hideFlags = HideFlags.HideAndDontSave, filterMode = FilterMode};
            rt.Create();
            var mats = r.materials; // instance materials so shared asset files are never mutated
            foreach(var m in mats) {
                if(!m) continue;
                if(m.HasProperty("_ReflectionTex")) m.SetTexture("_ReflectionTex", rt);
                if(m.HasProperty("_ReflectionTexOther")) m.SetTexture("_ReflectionTexOther", rt);
            }
            states.Add(new MirrorState {renderer = r, planeObject = r.gameObject, texture = rt, width = w, height = h});
        }
        initialized = true;
        if(!GraphicsSettings.currentRenderPipeline) EnsureCameraRelays();
    }

    static void AddRenderers(GameObject go, List<Renderer> output) {
        var r = go.GetComponent<Renderer>();
        if(r && !output.Contains(r)) output.Add(r);
        foreach(var child in go.GetComponentsInChildren<Renderer>(false)) {
            if(!output.Contains(child)) output.Add(child);
        }
    }

    Vector3 ComputeNormal(Transform t) {
        Vector3 n;
        switch(UpVector) {
            case 1: n = t.right; break;
            case 3: n = t.forward; break;
            case 4: n = -t.up; break;
            case 5: n = -t.up; break;
            case 6: n = -t.forward; break;
            case 2: default: n = t.up; break; // native GetNormal case 2 = Transform.get_up; Unity Plane mesh normal is up
        }
        return n.sqrMagnitude > 0.001f ? n.normalized : Vector3.up;
    }

    public void RenderReflectionNow(bool force) {
        var source = _cameraAttached ? _cameraAttached : (_camera ? _camera : (Camera.main ? Camera.main : FindObjectOfType<Camera>()));
        RenderFromCamera(source, force);
    }

    public void RenderFromCamera(Camera source, bool force) {
        if(!IsEnabled || isRendering || !source) return;
        EnsureInitialized();
        if(!reflectionCamera || source == reflectionCamera) return;

        isRendering = true;
        try {
            foreach(var st in states) {
                if(!st.renderer || !st.planeObject || !st.texture) continue;
                bool visible = force || DrawAlways || IsMirrorVisible(source, st);
                if(!visible) continue;
                RenderOneMirror(source, st);
            }
            if(UIImage) {
                var first = states.Count > 0 ? states[0] : null;
                if(first != null && first.texture) UIImage.texture = first.texture;
            }
        } finally {
            isRendering = false;
            GL.invertCulling = false;
        }
    }

    bool IsMirrorVisible(Camera source, MirrorState st) {
        if(Cull && CullDistance > 0f && Vector3.Distance(source.transform.position, st.planeObject.transform.position) > CullDistance) return false;
        var planes = GeometryUtility.CalculateFrustumPlanes(source);
        return GeometryUtility.TestPlanesAABB(planes, st.renderer.bounds);
    }

    void RenderOneMirror(Camera source, MirrorState st) {
        Vector3 planePos = st.planeObject.transform.position;
        Vector3 normal = ComputeNormal(st.planeObject.transform);
        Vector3 toCam = source.transform.position - planePos;
        if(Vector3.Dot(normal, toCam) < 0f) normal = -normal; // face the viewer
        LastMirrorNormal = normal;
        LastMirrorPosition = planePos;

        var rc = reflectionCamera;
        rc.transform.SetParent(null, false);
        rc.nearClipPlane = source.nearClipPlane;
        rc.farClipPlane = source.farClipPlane;
        rc.fieldOfView = FOV > 0f ? FOV : source.fieldOfView;
        rc.orthographic = source.orthographic;
        rc.orthographicSize = source.orthographicSize;
        rc.clearFlags = ClearBackGround ? source.clearFlags : CameraClearFlags.SolidColor;
        rc.backgroundColor = ClearColor.a > 0f ? ClearColor : source.backgroundColor;
        rc.allowHDR = HDR && source.allowHDR;
        rc.cullingMask = ReflectLayers.value;
        rc.targetTexture = st.texture;

        // Reflection world-to-camera matrix: V_reflected = V_main * R_plane
        Vector4 planeEq = new Vector4(normal.x, normal.y, normal.z, -Vector3.Dot(normal, planePos));
        Matrix4x4 reflection = ReflectionMatrix(planeEq);
        rc.worldToCameraMatrix = source.worldToCameraMatrix * reflection;

        // Oblique near clipping at the mirror plane (slightly offset to avoid self-plane bleed).
        Vector3 clipPos = planePos + normal * Mathf.Max(0.001f, ClipPlaneOffset);
        Vector4 camSpacePlane = CameraSpacePlane(rc, clipPos, normal, 1f);
        rc.projectionMatrix = CalculateObliqueMatrix(source.projectionMatrix, camSpacePlane);

        bool prevRendererEnabled = st.renderer.enabled;
        st.renderer.enabled = false; // avoid rendering the mirror surface into its own reflection
        bool prevInvert = GL.invertCulling;
        try {
            GL.invertCulling = !prevInvert;
            if(reflectionContext.HasValue) UniversalRenderPipeline.RenderSingleCamera(reflectionContext.Value,rc);
            else rc.Render();
        } finally {
            GL.invertCulling = prevInvert;
            st.renderer.enabled = prevRendererEnabled;
            rc.targetTexture = null;
        }
        RenderedFrames++;
    }

    public static Matrix4x4 ReflectionMatrix(Vector4 plane) {
        // plane = (nx, ny, nz, w) with nx*x + ny*y + nz*z + w = 0
        float x = plane.x, y = plane.y, z = plane.z, w = plane.w;
        Matrix4x4 m = Matrix4x4.identity;
        m.m00 = 1f - 2f * x * x; m.m01 = -2f * x * y;     m.m02 = -2f * x * z;     m.m03 = -2f * w * x;
        m.m10 = -2f * y * x;     m.m11 = 1f - 2f * y * y; m.m12 = -2f * y * z;     m.m13 = -2f * w * y;
        m.m20 = -2f * z * x;     m.m21 = -2f * z * y;     m.m22 = 1f - 2f * z * z; m.m23 = -2f * w * z;
        m.m30 = 0f;              m.m31 = 0f;              m.m32 = 0f;              m.m33 = 1f;
        return m;
    }

    Vector4 CameraSpacePlane(Camera cam, Vector3 pos, Vector3 normal, float sideSign) {
        Matrix4x4 m = cam.worldToCameraMatrix;
        Vector3 cpos = m.MultiplyPoint(pos);
        Vector3 cnormal = m.MultiplyVector(normal).normalized * sideSign;
        return new Vector4(cnormal.x, cnormal.y, cnormal.z, -Vector3.Dot(cpos, cnormal));
    }

    static Matrix4x4 CalculateObliqueMatrix(Matrix4x4 projection, Vector4 clipPlane) {
        Vector4 q = projection.inverse * new Vector4(
            Mathf.Sign(clipPlane.x), Mathf.Sign(clipPlane.y), 1.0f, 1.0f);
        Vector4 c = clipPlane * (2.0f / Vector4.Dot(clipPlane, q));
        Matrix4x4 p = projection;
        p.m20 = c.x - p.m30;
        p.m21 = c.y - p.m31;
        p.m22 = c.z - p.m32;
        p.m23 = c.w - p.m33;
        return p;
    }

    void CleanupStatesOnly() {
        foreach(var st in states) {
            if(st.texture) {
                st.texture.Release();
                Destroy(st.texture);
            }
        }
        states.Clear();
    }

    void CleanupRuntime() {
        CleanupStatesOnly();
        foreach(var r in relays) if(r) Destroy(r);
        relays.Clear();
        if(reflectionCamera) {
            Destroy(reflectionCamera.gameObject);
            reflectionCamera = null;
        }
        initialized = false;
    }
}
}
