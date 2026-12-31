Shader "Manaka/NTRMaster/UnlitTexture" {
 Properties { _MainTex ("Texture", 2D) = "white" {} }
 SubShader {
  Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
  Pass {
   Name "Unlit"
   Tags { "LightMode"="SRPDefaultUnlit" }
   HLSLPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #pragma multi_compile_fog
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
   TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
   CBUFFER_START(UnityPerMaterial)
    float4 _MainTex_ST;
   CBUFFER_END
   struct V { float4 pos:SV_POSITION; float2 uv:TEXCOORD0; half fog:TEXCOORD1; };
   V vert(float4 positionOS:POSITION,float2 uv:TEXCOORD0){
    V o; o.pos=TransformObjectToHClip(positionOS.xyz);o.uv=TRANSFORM_TEX(uv,_MainTex);
    o.fog=ComputeFogFactor(o.pos.z);return o;
   }
   half4 frag(V i):SV_Target{
    half4 c=SAMPLE_TEXTURE2D(_MainTex,sampler_MainTex,i.uv);
    return half4(MixFog(c.rgb,i.fog),c.a);
   }
   ENDHLSL
  }
 }
}
