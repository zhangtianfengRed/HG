from edit import *
addfile('ManakaMaterialImporter.cs',A/'Editor')
for n in ['World','Characters']:
 d=A/'ManakaImports'/n;d.mkdir(exist_ok=True,parents=True);meta(d.parent);meta(d)
p=A/'Restored/HS2Fabric.shader'
s=original(p);body=s[s.index('   float2 uv=IN.uv_MainTex;'):s.index('   o.Alpha=1;')].replace('fixed4','half4')
write(p,s[:s.index(' SubShader {')]+""" SubShader {
  Tags {"RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry"}
  Cull Off
  Pass {
   Tags { "LightMode"="UniversalForward" }
   HLSLPROGRAM
   #pragma target 3.5
   #pragma vertex Vert
   #pragma fragment Frag
   #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
   #pragma multi_compile_fragment _ _SHADOWS_SOFT
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
   sampler2D _MainTex,_Mask,_MetalMap,_NormalMap,_AO,_Weave;
   float4 _MainTex_ST,_Weave_ST;
   half4 _Color,_DyeR,_DyeG,_DyeB,_Metal,_Gloss;
   half _Packed,_Strength,_Cutoff;
   struct V {float4 pos:SV_POSITION;float3 world:TEXCOORD0;half3 normal:TEXCOORD1;half4 tangent:TEXCOORD2;float2 uv_MainTex:TEXCOORD3;float2 uv_Weave:TEXCOORD4;};
   V Vert(float3 pos:POSITION,half3 normal:NORMAL,half4 tangent:TANGENT,float2 uv:TEXCOORD0){
    V v;
    v.world=TransformObjectToWorld(pos);
    v.pos=TransformWorldToHClip(v.world);
    v.normal=TransformObjectToWorldNormal(normal);
    v.tangent=half4(TransformObjectToWorldDir(tangent.xyz),tangent.w*GetOddNegativeScale());
    v.uv_MainTex=TRANSFORM_TEX(uv,_MainTex);
    v.uv_Weave=TRANSFORM_TEX(uv,_Weave);
    return v;
   }
   struct Cloth {half3 Normal,Albedo;half Metallic,Smoothness,Occlusion;};
   half4 Frag(V IN):SV_Target{
   Cloth o;
"""+body+"""   half3 n=normalize(IN.normal*o.Normal.z+IN.tangent.xyz*o.Normal.x+cross(IN.normal,IN.tangent.xyz)*IN.tangent.w*o.Normal.y);
   Light sun=GetMainLight(TransformWorldToShadowCoord(IN.world));
   half3 h=SafeNormalize(sun.direction+GetWorldSpaceNormalizeViewDir(IN.world));
   half diffuse=smoothstep(-.16h,.35h,dot(n,sun.direction));
   half spec=pow(saturate(dot(n,h)),lerp(8.0h,96.0h,o.Smoothness))*o.Smoothness;
   half3 lit=o.Albedo*diffuse+lerp(half3(.08h,.08h,.08h),o.Albedo,o.Metallic)*spec;
   return half4(o.Albedo*SampleSH(n)*o.Occlusion+lit*sun.color*sun.shadowAttenuation,1);
   }
   ENDHLSL
  }
 }
}
""")
p=A/'Restored/MirrorManager.cs';s=original(p)
s=s.replace('using UnityEngine;','using UnityEngine;\nusing UnityEngine.Rendering;\nusing UnityEngine.Rendering.Universal;')
s=s.replace('    void OnEnable() {','''    ScriptableRenderContext? reflectionContext;
    void BeforeUrpCamera(ScriptableRenderContext context, Camera cam) {
        if(!(GraphicsSettings.currentRenderPipeline is UniversalRenderPipelineAsset) ||
            isRendering || !cam || cam.cameraType!=CameraType.Game || cam.targetTexture || cam==reflectionCamera) return;
        reflectionContext=context;
        try { RenderFromCamera(cam,false); }
        finally { reflectionContext=null; }
    }
    void OnEnable() {
        RenderPipelineManager.beginCameraRendering+=BeforeUrpCamera;''').replace('    void OnDisable() {','    void OnDisable() {\n        RenderPipelineManager.beginCameraRendering-=BeforeUrpCamera;')
s=s.replace('        EnsureCameraRelays();','        if(!GraphicsSettings.currentRenderPipeline) EnsureCameraRelays();').replace('            rc.Render();','''            if(reflectionContext.HasValue) UniversalRenderPipeline.RenderSingleCamera(reflectionContext.Value,rc);
            else rc.Render();''')
write(p,s)

