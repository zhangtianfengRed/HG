Shader "Recovered/WardrobeToon" {
 Properties {
  _Color ("Base tint",Color)=(1,1,1,1)
  _Shine ("Highlight strength",Range(0,1))=1
  [HideInInspector] _Mode ("Alpha mode",Float)=0
  [HideInInspector] _Cull ("Cull",Float)=2
  [HideInInspector] _Src ("Source",Float)=1
  [HideInInspector] _Dst ("Destination",Float)=0
  [HideInInspector] _Write ("Depth write",Float)=1
  _MainTex ("MainTex",2D)="white" {}
  _Adjust ("Adjust",2D)="white" {}
  _AlphaMask ("AlphaMask",2D)="white" {}
  _Layer2 ("Layer2",2D)="white" {}
  _Mask2 ("Mask2",2D)="white" {}
  _Layer3 ("Layer3",2D)="white" {}
  _Mask3 ("Mask3",2D)="white" {}
  [Normal] _BumpMap ("BumpMap",2D)="bump" {}
  [Normal] _DetailBump ("DetailBump",2D)="bump" {}
  _DetailMask ("DetailMask",2D)="white" {}
  _BorderMap ("BorderMap",2D)="white" {}
  _ShadeMask ("ShadeMask",2D)="white" {}
  _ShadeTex ("ShadeTex",2D)="white" {}
  _SmoothMap ("SmoothMap",2D)="white" {}
  _MetalMap ("MetalMap",2D)="white" {}
  _EdgeMap ("EdgeMap",2D)="white" {}
  _Cap1 ("Cap1",2D)="white" {}
  _CapMask1 ("CapMask1",2D)="white" {}
  _Cap2 ("Cap2",2D)="white" {}
  _CapMask2 ("CapMask2",2D)="white" {}
  _WidthMask ("WidthMask",2D)="white" {}
  _GlowMap ("GlowMap",2D)="white" {}
  [HideInInspector] _HSVG ("HSVG",Vector)=(0,0,0,0)
  [HideInInspector] _Alpha ("Alpha",Vector)=(0,0,0,0)
  [HideInInspector] _Tint2 ("Tint2",Vector)=(0,0,0,0)
  [HideInInspector] _Tint3 ("Tint3",Vector)=(0,0,0,0)
  [HideInInspector] _UV2 ("UV2",Vector)=(0,0,0,0)
  [HideInInspector] _UV3 ("UV3",Vector)=(0,0,0,0)
  [HideInInspector] _Layers ("Layers",Vector)=(0,0,0,0)
  [HideInInspector] _Bump ("Bump",Vector)=(0,0,0,0)
  [HideInInspector] _BumpUV ("BumpUV",Vector)=(0,0,0,0)
  [HideInInspector] _LightLimits ("LightLimits",Vector)=(0,0,0,0)
  [HideInInspector] _Shade ("Shade",Vector)=(0,0,0,0)
  [HideInInspector] _DeepShade ("DeepShade",Vector)=(0,0,0,0)
  [HideInInspector] _ShadowSettings ("ShadowSettings",Vector)=(0,0,0,0)
  [HideInInspector] _DeepSettings ("DeepSettings",Vector)=(0,0,0,0)
  [HideInInspector] _Reflect ("Reflect",Vector)=(0,0,0,0)
  [HideInInspector] _SpecTint ("SpecTint",Vector)=(0,0,0,0)
  [HideInInspector] _EdgeTint ("EdgeTint",Vector)=(0,0,0,0)
  [HideInInspector] _Edge ("Edge",Vector)=(0,0,0,0)
  [HideInInspector] _CapColor1 ("CapColor1",Vector)=(0,0,0,0)
  [HideInInspector] _CapColor2 ("CapColor2",Vector)=(0,0,0,0)
  [HideInInspector] _CapParams1 ("CapParams1",Vector)=(0,0,0,0)
  [HideInInspector] _CapParams2 ("CapParams2",Vector)=(0,0,0,0)
  [HideInInspector] _OutlineTint ("OutlineTint",Vector)=(0,0,0,0)
  [HideInInspector] _Line ("Line",Vector)=(0,0,0,0)
  [HideInInspector] _Glow ("Glow",Vector)=(0,0,0,0)
 }
 SubShader {
  Tags { "Queue"="Geometry" "RenderType"="Opaque" }
  CGINCLUDE
  #include "UnityCG.cginc"
  UNITY_DECLARE_TEX2D(_MainTex);
  UNITY_DECLARE_TEX2D_NOSAMPLER(_Adjust);
  UNITY_DECLARE_TEX2D_NOSAMPLER(_AlphaMask);
  UNITY_DECLARE_TEX2D_NOSAMPLER(_Layer2);
  UNITY_DECLARE_TEX2D_NOSAMPLER(_Mask2);
  UNITY_DECLARE_TEX2D_NOSAMPLER(_Layer3);
  UNITY_DECLARE_TEX2D_NOSAMPLER(_Mask3);
  UNITY_DECLARE_TEX2D_NOSAMPLER(_BumpMap);
  UNITY_DECLARE_TEX2D_NOSAMPLER(_DetailBump);
  UNITY_DECLARE_TEX2D_NOSAMPLER(_DetailMask);
  UNITY_DECLARE_TEX2D_NOSAMPLER(_BorderMap);
  UNITY_DECLARE_TEX2D_NOSAMPLER(_ShadeMask);
  UNITY_DECLARE_TEX2D_NOSAMPLER(_ShadeTex);
  UNITY_DECLARE_TEX2D_NOSAMPLER(_SmoothMap);
  UNITY_DECLARE_TEX2D_NOSAMPLER(_MetalMap);
  UNITY_DECLARE_TEX2D_NOSAMPLER(_EdgeMap);
  UNITY_DECLARE_TEX2D_NOSAMPLER(_Cap1);
  UNITY_DECLARE_TEX2D_NOSAMPLER(_CapMask1);
  UNITY_DECLARE_TEX2D_NOSAMPLER(_Cap2);
  UNITY_DECLARE_TEX2D_NOSAMPLER(_CapMask2);
  UNITY_DECLARE_TEX2D(_WidthMask);
  UNITY_DECLARE_TEX2D_NOSAMPLER(_GlowMap);
  #define READMAP(t,uv) UNITY_SAMPLE_TEX2D_SAMPLER(t,_MainTex,uv)
  float4 _MainTex_ST, _Color;
  float4 _HSVG;
  float4 _Alpha;
  float4 _Tint2;
  float4 _Tint3;
  float4 _UV2;
  float4 _UV3;
  float4 _Layers;
  float4 _Bump;
  float4 _BumpUV;
  float4 _LightLimits;
  float4 _Shade;
  float4 _DeepShade;
  float4 _ShadowSettings;
  float4 _DeepSettings;
  float4 _Reflect;
  float4 _SpecTint;
  float4 _EdgeTint;
  float4 _Edge;
  float4 _CapColor1;
  float4 _CapColor2;
  float4 _CapParams1;
  float4 _CapParams2;
  float4 _OutlineTint;
  float4 _Line;
  float4 _Glow;
  float _Mode, _Shine;
  float alphaOf(float a,float2 uv) {
    if(_Mode<.5) return 1;
    float m=saturate(READMAP(_AlphaMask,uv).r*_Alpha.z+_Alpha.y);
    if(_Alpha.x>.5)a=_Alpha.x<1.5?m:a*m;
    clip(a-max(.001,_Alpha.w));
    return a;
  }
  float3 composite(float3 baseCol,float3 layer,float amt,float mode) {
    float3 result=mode<.5?layer:mode<1.5?baseCol+layer:mode<2.5?1-(1-baseCol)*(1-layer):baseCol*layer;
    return lerp(baseCol,result,saturate(amt));
  }
  float tonal(float val,float border,float blur) {
    float radius=max(.001,blur*.5);
    return smoothstep(border-radius,border+radius,val);
  }
  float3 correction(float3 rgb) {
    rgb=pow(max(0,rgb),max(.001,_HSVG.w));
    float4 K=float4(0,-1.0/3.0,2.0/3.0,-1);
    float4 p=lerp(float4(rgb.bg,K.wz),float4(rgb.gb,K.xy),step(rgb.b,rgb.g));
    float4 q=lerp(float4(p.xyw,rgb.r),float4(rgb.r,p.yzx),step(p.x,rgb.r));
    float d=q.x-min(q.w,q.y);
    float h=abs(q.z+(q.w-q.y)/(6*d+1e-8))+_HSVG.x;
    float3 wheel=saturate(abs(frac(h+float3(0,2.0/3.0,1.0/3.0))*6-3)-1);
    return q.x*_HSVG.z*lerp(float3(1,1,1),wheel,saturate(d/(q.x+1e-8)*_HSVG.y));
  }
  ENDCG
  Pass {
    Name "BASE"
    Tags { "LightMode"="ForwardBase" }
    Cull [_Cull]
    ZWrite [_Write]
    Blend [_Src] [_Dst]
    CGPROGRAM
    #pragma target 4.5
    #pragma vertex vert
    #pragma fragment frag
    #pragma multi_compile_fwdbase nolightmap nodirlightmap nodynlightmap novertexlight
    #include "Lighting.cginc"
    #include "AutoLight.cginc"
    struct vary {
        float4 pos:SV_POSITION;
        float2 uv:TEXCOORD0;
        float3 n:TEXCOORD1;
        float4 t:TEXCOORD2;
        float3 w:TEXCOORD3;
        SHADOW_COORDS(4)
    };
    vary vert(appdata_full v) {
        vary o; o.pos=UnityObjectToClipPos(v.vertex);
        o.uv=TRANSFORM_TEX(v.texcoord,_MainTex);
        o.n=UnityObjectToWorldNormal(v.normal);
        o.t=float4(UnityObjectToWorldDir(v.tangent.xyz),v.tangent.w*unity_WorldTransformParams.w);
        o.w=mul(unity_ObjectToWorld,v.vertex).xyz;
        TRANSFER_SHADOW(o);
        return o;
    }
    float4 frag(vary i,float facing:VFACE):SV_Target {
        float2 uv=i.uv;
        float4 src=UNITY_SAMPLE_TEX2D(_MainTex,uv);
        float alpha=alphaOf(src.a*_Color.a,uv);
        float3 col=lerp(src.rgb,correction(src.rgb),READMAP(_Adjust,uv).r)*_Color.rgb;
        if(_Layers.x>.5) {
            float4 layer=READMAP(_Layer2,uv*_UV2.xy+_UV2.zw)*_Tint2;
            col=composite(col,layer.rgb,layer.a*READMAP(_Mask2,uv).r,_Layers.y);
        }
        if(_Layers.z>.5) {
            float4 layer=READMAP(_Layer3,uv*_UV3.xy+_UV3.zw)*_Tint3;
            col=composite(col,layer.rgb,layer.a*READMAP(_Mask3,uv).r,_Layers.w);
        }
        float3 n=normalize(i.n);
        if((abs(_Bump.x)+abs(_Bump.y))>0 && dot(i.t.xyz,i.t.xyz)>.001) {
            float2 xy=UnpackNormal(READMAP(_BumpMap,uv)).xy*_Bump.x;
            xy+=UnpackNormal(READMAP(_DetailBump,uv*_BumpUV.xy+_BumpUV.zw)).xy*_Bump.y*READMAP(_DetailMask,uv).r;
            float3 t=normalize(i.t.xyz);
            n=normalize(t*xy.x+cross(n,t)*i.t.w*xy.y+n*sqrt(max(.0001,1-dot(xy,xy))));
        }
        if(facing<0 && _Bump.z>.5)n=-n;
        float3 viewDir=normalize(_WorldSpaceCameraPos.xyz-i.w);
        float3 lightDir=normalize(UnityWorldSpaceLightDir(i.w));
        float attenuation=SHADOW_ATTENUATION(i);
        float3 indirect=max(0,ShadeSH9(float4(n,1)));
        // Restrict the combined light before tinting. Materials with no shadow layer keep their painted shade.
        float3 irradiance=clamp(indirect+_LightColor0.rgb,_LightLimits.x,max(_LightLimits.x,_LightLimits.y));
        irradiance=lerp(irradiance,Luminance(irradiance).xxx,_LightLimits.w);
        irradiance=lerp(irradiance,float3(1,1,1),_LightLimits.z);
        float3 light=irradiance;
        if(_ShadowSettings.z>0) {
            float nl=saturate(dot(n,lightDir)*.5+.5)*lerp(1,attenuation,_ShadowSettings.w);
            float2 border=READMAP(_BorderMap,uv).rg;
            float first=tonal(nl*border.r,_ShadowSettings.x,_ShadowSettings.y);
            float deep=tonal(nl*border.g,_DeepSettings.x,_DeepSettings.y);
            float3 shade=lerp(_Shade.rgb*READMAP(_ShadeTex,uv).rgb,float3(1,1,1),first);
            shade=lerp(shade,_DeepShade.rgb,(1-deep)*_DeepShade.a);
            shade=lerp(shade,shade*col,_DeepSettings.w);
            light=lerp(irradiance,min(irradiance,irradiance*shade+indirect*_DeepSettings.z),_ShadowSettings.z*READMAP(_ShadeMask,uv).r);
        }
        float3 res=col*light;
        if(_Reflect.x+_Reflect.w>0) {
            float gloss=saturate(_Reflect.y*READMAP(_SmoothMap,uv).r);
            float metal=saturate(_Reflect.z*READMAP(_MetalMap,uv).r);
            float3 spec=lerp(float3(.04,.04,.04),col,metal)*_SpecTint.rgb*_SpecTint.a;
            float nh=saturate(dot(n,normalize(viewDir+lightDir)));
            float lobe=pow(nh,exp2(2+9*gloss))*max(0,dot(n,lightDir))*attenuation;
            res+=spec*_Shine*(_Reflect.x*lobe*_LightColor0.rgb+_Reflect.w*indirect*gloss*gloss);
        }
        float2 cuv=mul((float3x3)UNITY_MATRIX_V,n).xy*.5+.5;
        if(_CapParams1.x>0) {
            float4 cap=READMAP(_Cap1,cuv)*_CapColor1;
            cap.rgb*=lerp(float3(1,1,1),col,_CapParams1.z)*lerp(float3(1,1,1),irradiance,_CapParams1.w);
            res=composite(res,cap.rgb,_Shine*cap.a*_CapParams1.x*READMAP(_CapMask1,uv).r,_CapParams1.y);
        }
        if(_CapParams2.x>0) {
            float4 cap=READMAP(_Cap2,cuv)*_CapColor2;
            cap.rgb*=lerp(float3(1,1,1),col,_CapParams2.z)*lerp(float3(1,1,1),irradiance,_CapParams2.w);
            res=composite(res,cap.rgb,_Shine*cap.a*_CapParams2.x*READMAP(_CapMask2,uv).r,_CapParams2.y);
        }
        if(_Edge.x>0) {
            float rim=pow(saturate(1-abs(dot(viewDir,n))),max(.001,_Edge.y));
            res+=_Shine*tonal(rim,_Edge.z,_Edge.w)*_EdgeTint.rgb*_EdgeTint.a*READMAP(_EdgeMap,uv).rgb;
        }
        return float4(res+_Glow.rgb*READMAP(_GlowMap,uv).rgb,alpha);
    }
    ENDCG
  }
  Pass {
    Name "BORDER"
    Tags { "LightMode"="Always" }
    Cull Front
    ZWrite Off
    Blend SrcAlpha OneMinusSrcAlpha
    CGPROGRAM
    #pragma target 4.5
    #pragma vertex edgeVert
    #pragma fragment edgeFrag
    struct edgeVary {float4 pos:SV_POSITION;float2 uv:TEXCOORD0;};
    edgeVary edgeVert(appdata_full v) {
        edgeVary o;
        o.uv=TRANSFORM_TEX(v.texcoord,_MainTex);
        // Only the width texture is bound in this vertex stage. Its sampler must belong to it.
        #if defined(UNITY_SAMPLE_TEX2D_LOD)
            float mask=UNITY_SAMPLE_TEX2D_LOD(_WidthMask,o.uv,0).r;
        #else
            float mask=tex2Dlod(_WidthMask,float4(o.uv,0,0)).r;
        #endif
        float width=_Line.x*mask;
        float3 wp=mul(unity_ObjectToWorld,v.vertex).xyz+UnityObjectToWorldNormal(v.normal)*width;
        o.pos=mul(UNITY_MATRIX_VP,float4(wp,1));
        return o;
    }
    float4 edgeFrag(edgeVary i):SV_Target {
        clip(_Line.x-.000001);
        float a=alphaOf(UNITY_SAMPLE_TEX2D(_MainTex,i.uv).a*_Color.a,i.uv);
        return float4(_OutlineTint.rgb,_OutlineTint.a*a);
    }
    ENDCG
  }
  Pass {
    Name "SHADOWCASTER"
    Tags {"LightMode"="ShadowCaster"}
    ZWrite On
    Cull [_Cull]
    CGPROGRAM
    #pragma target 4.5
    #pragma vertex shadowVert
    #pragma fragment shadowFrag
    #pragma multi_compile_shadowcaster
    struct shadowVary {V2F_SHADOW_CASTER; float2 uv:TEXCOORD1;};
    shadowVary shadowVert(appdata_base v) {
        shadowVary o;
        o.uv=TRANSFORM_TEX(v.texcoord,_MainTex);
        TRANSFER_SHADOW_CASTER_NORMALOFFSET(o)
        return o;
    }
    float4 shadowFrag(shadowVary i):SV_Target {
        float a=alphaOf(UNITY_SAMPLE_TEX2D(_MainTex,i.uv).a*_Color.a,i.uv);
        clip(a-.1);
        SHADOW_CASTER_FRAGMENT(i)
    }
    ENDCG
  }
 }
 Fallback Off
}
