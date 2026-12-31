Shader "Recovered/HS2 Fabric" {
 Properties {
  _MainTex ("Base",2D)="white"{}
  _Mask ("Dye mask RGB",2D)="black"{}
  _Color ("Base dye",Color)=(1,1,1,1)
  _DyeR ("Red region",Color)=(1,1,1,1)
  _DyeG ("Green region",Color)=(1,1,1,1)
  _DyeB ("Blue region",Color)=(1,1,1,1)
  _Metal ("Metal by region",Vector)=(0,0,0,0)
  _Gloss ("Gloss by region",Vector)=(.4,.4,.4,.4)
  _MetalMap ("Metal and gloss",2D)="white"{}
  _NormalMap ("Normal XY or AG",2D)="gray"{}
  _Packed ("AG encoding",Float)=0
  _Strength ("Normal strength",Range(0,1))=0
  _AO ("Occlusion",2D)="white"{}
  _Weave ("Fabric detail",2D)="white"{}
  _Cutoff ("Cutout",Range(0,1))=0
  [HideInInspector] _Preview ("Preview",2D)="black"{}
 }
 SubShader {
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
   float2 uv=IN.uv_MainTex;
   half4 baseTex=tex2D(_MainTex,uv);
   clip(baseTex.a-_Cutoff);
   half3 mask=tex2D(_Mask,uv).rgb;
   half total=mask.r+mask.g+mask.b;
   half4 w=half4(saturate(1-total),mask)/max(1.0h,total);
   half3 tint=w.x*_Color.rgb+w.y*_DyeR.rgb+w.z*_DyeG.rgb+w.w*_DyeB.rgb;
   half4 mg=tex2D(_MetalMap,uv);
   half4 bump=tex2D(_NormalMap,uv);
   half2 xy=(half2(lerp(bump.r,bump.a,_Packed),bump.g)*2-1)*_Strength;
   o.Normal=normalize(half3(xy,sqrt(saturate(1-dot(xy,xy)))));
   half detail=tex2D(_Weave,IN.uv_Weave).r;
   o.Albedo=baseTex.rgb*tint*lerp(.93h,1.0h,detail);
   o.Metallic=saturate(mg.r*dot(_Metal,w));
   o.Smoothness=saturate(dot(_Gloss,w)*lerp(.6h,1.2h,mg.a)*lerp(.7h,1.0h,detail));
   o.Occlusion=tex2D(_AO,uv).g;
   half3 n=normalize(IN.normal*o.Normal.z+IN.tangent.xyz*o.Normal.x+cross(IN.normal,IN.tangent.xyz)*IN.tangent.w*o.Normal.y);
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
