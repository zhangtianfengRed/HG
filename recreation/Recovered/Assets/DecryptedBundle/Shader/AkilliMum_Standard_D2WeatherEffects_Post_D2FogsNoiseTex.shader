Shader "AkilliMum/Standard/D2WeatherEffects/Post/D2FogsNoiseTex" {
	Properties {
		[HideInInspector] _CameraSpeedMultiplier ("Camera Speed Multiplier", Float) = 1
		[HideInInspector] _UVChangeX ("UV Change X", Float) = 1
		[HideInInspector] _UVChangeY ("UV Change Y", Float) = 1
		[HideInInspector] _Size ("Size", Float) = 2
		[HideInInspector] _Speed ("Horizontal Speed", Float) = 0.2
		[HideInInspector] _VSpeed ("Vertical Speed", Float) = 0
		[HideInInspector] _Density ("Density", Float) = 1
		[HideInInspector] _MainTex ("Base (RGB)", 2D) = "white" {}
		[HideInInspector] _Color ("Color", Vector) = (1,1,1,1)
		[HideInInspector] _DarkMode ("Dark Mode", Float) = 0
		[HideInInspector] _DarkMultiplier ("Dark Multiplier", Float) = 1
		[HideInInspector] _NoiseTex ("Noise", 2D) = "white" {}
	}
	//DummyShaderTextExporter
	SubShader{
		Tags { "RenderType"="Opaque" }
		LOD 200

		Pass
		{
			HLSLPROGRAM
			#pragma vertex vert
			#pragma fragment frag

			float4x4 unity_ObjectToWorld;
			float4x4 unity_MatrixVP;
			float4 _MainTex_ST;

			struct Vertex_Stage_Input
			{
				float4 pos : POSITION;
				float2 uv : TEXCOORD0;
			};

			struct Vertex_Stage_Output
			{
				float2 uv : TEXCOORD0;
				float4 pos : SV_POSITION;
			};

			Vertex_Stage_Output vert(Vertex_Stage_Input input)
			{
				Vertex_Stage_Output output;
				output.uv = (input.uv.xy * _MainTex_ST.xy) + _MainTex_ST.zw;
				output.pos = mul(unity_MatrixVP, mul(unity_ObjectToWorld, input.pos));
				return output;
			}

			Texture2D<float4> _MainTex;
			SamplerState sampler_MainTex;
			float4 _Color;

			struct Fragment_Stage_Input
			{
				float2 uv : TEXCOORD0;
			};

			float4 frag(Fragment_Stage_Input input) : SV_TARGET
			{
				return _MainTex.Sample(sampler_MainTex, input.uv.xy) * _Color;
			}

			ENDHLSL
		}
	}
}