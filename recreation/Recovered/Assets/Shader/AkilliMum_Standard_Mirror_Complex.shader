Shader "AkilliMum/Standard/Mirror/Complex" {
	Properties {
		_Color ("Color", Color) = (1,1,1,1)
		_MainTex ("Albedo", 2D) = "white" {}
		_ReflectionTex ("Reflection Texture", 2D) = "black" {}
		_ReflectionTexOther ("Other Reflection Texture", 2D) = "black" {}
		_ReflectionIntensity ("Reflection Intensity", Range(0,2)) = 1
		_Glossiness ("Smoothness", Range(0, 1)) = 0.5
		_Metallic ("Metallic", Range(0, 1)) = 0
		_MaskTex ("Mask", 2D) = "white" {}
		_EnableMask ("Enable Mask", Float) = 0
	}
	SubShader {
		Tags { "RenderType" = "Opaque" }
		LOD 200
		Cull Off ZWrite On

		Pass {
			CGPROGRAM
			#pragma vertex vert
			#pragma fragment frag
			#include "UnityCG.cginc"

			sampler2D _ReflectionTex;
			sampler2D _MainTex;
			sampler2D _MaskTex;
			float4 _MainTex_ST;
			fixed4 _Color;
			float _ReflectionIntensity;
			float _EnableMask;

			struct appdata {
				float4 vertex : POSITION;
				float2 uv : TEXCOORD0;
			};

			struct v2f {
				float4 pos : SV_POSITION;
				float4 screenPos : TEXCOORD0;
				float2 uv : TEXCOORD1;
			};

			v2f vert(appdata v) {
				o.pos = UnityObjectToClipPos(v.vertex);
				o.screenPos = ComputeScreenPos(o.pos);
				o.uv = TRANSFORM_TEX(v.uv, _MainTex);
				return o;
			}

			fixed4 frag(v2f i) : SV_Target {
				float2 screenUV = i.screenPos.xy / max(i.screenPos.w, 1e-5);
				fixed3 refl = tex2D(_ReflectionTex, screenUV).rgb;
				fixed mask = _EnableMask > 0 ? tex2D(_MaskTex, i.uv).r : 1.0;
				fixed3 col = refl * max(_ReflectionIntensity, 0.0001) * mask;
				return fixed4(col, 1);
			}
			ENDCG
		}
	}
	Fallback Off
}
