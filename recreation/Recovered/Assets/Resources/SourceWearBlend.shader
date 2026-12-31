Shader "Recovered/SourceWearBlend" {
 Properties {
  _MainTex ("Albedo", 2D) = "white" {}
  _Color ("Color", Color) = (1,1,1,1)
  _AlphaMask ("Alpha", 2D) = "white" {}
  _MaskMode ("Alpha mode", Float) = 0
  _Cutoff ("Cutoff", Range(0,1)) = .1
  [Normal] _BumpMap ("Normal", 2D) = "bump" {}
  _MetallicGlossMap ("Metal", 2D) = "white" {}
  _HasMetal ("Has map", Float) = 0
  _Metallic ("Metallic", Range(0,1)) = 0
  _Glossiness ("Smoothness", Range(0,1)) = .25
  _EmissionMap ("Emission", 2D) = "white" {}
  _EmissionColor ("Emission color", Color) = (0,0,0,0)
 }
 SubShader {
  Tags {"Queue"="Transparent" "RenderType"="Transparent"}
  Cull Back
  ZWrite Off
  CGPROGRAM
  #pragma surface surf Standard alpha:fade fullforwardshadows
  #pragma target 3.0
  sampler2D _MainTex, _AlphaMask, _BumpMap, _MetallicGlossMap, _EmissionMap;
  half4 _Color, _EmissionColor;
  half _MaskMode, _Cutoff, _Metallic, _Glossiness, _HasMetal;
  struct Input { float2 uv_MainTex; };
  void surf(Input IN, inout SurfaceOutputStandard o) {
   float2 uv=IN.uv_MainTex;
   fixed4 c=tex2D(_MainTex,uv)*_Color;
   half mask=tex2D(_AlphaMask,uv).r;
   half alpha=_MaskMode<.5?c.a:(_MaskMode<1.5?mask:c.a*mask);
   clip(alpha-_Cutoff);
   o.Albedo=c.rgb;
   o.Normal=UnpackNormal(tex2D(_BumpMap,uv));
   half4 metal=tex2D(_MetallicGlossMap,uv);
   o.Metallic=lerp(_Metallic,metal.r,_HasMetal);
   o.Smoothness=_Glossiness*metal.a;
   o.Emission=tex2D(_EmissionMap,uv).rgb*_EmissionColor.rgb;
   o.Alpha=alpha;
  }
  ENDCG
 }
 FallBack "Transparent/Diffuse"
}
