Shader "AE/Leaves" {
	Properties {
		_Cutoff ("Mask Clip Value", Float) = 0.73
		_Color_Tilling ("Color_Tilling", Vector) = (0.9716981,0.9716981,0.9716981,0)
		_Color ("Color", Vector) = (0.9716981,0.9716981,0.9716981,0)
		_Scale_Normal ("Scale_Normal", Range(0, 3)) = 0
		_WindScale ("Wind Scale", Range(0, 1)) = 0.3622508
		_WindPower ("Wind Power", Range(0, 0.5)) = 0.2506492
		_WindSpeed ("Wind Speed", Range(0, 1)) = 0.2327153
		_Wind_Size ("Wind_Size", Range(0, 1)) = 0.5
		_Ambient_Occlusion ("Ambient_Occlusion", Range(0, 3)) = 0
		_Smoothness_Power ("Smoothness_Power", Range(-3, 3)) = 0
		_Tilling_Color ("Tilling_Color", Float) = 1.49
		_Base_Color ("Base_Color", 2D) = "white" {}
		_Mask ("Mask", 2D) = "white" {}
		_Noise ("Noise", 2D) = "black" {}
		[Normal] _Normal ("Normal", 2D) = "bump" {}
		_Tilling ("Tilling", Vector) = (0,0,0,0)
		[HideInInspector] _texcoord ("", 2D) = "white" {}
		[HideInInspector] __dirty ("", Float) = 1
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

			struct Vertex_Stage_Input
			{
				float4 pos : POSITION;
			};

			struct Vertex_Stage_Output
			{
				float4 pos : SV_POSITION;
			};

			Vertex_Stage_Output vert(Vertex_Stage_Input input)
			{
				Vertex_Stage_Output output;
				output.pos = mul(unity_MatrixVP, mul(unity_ObjectToWorld, input.pos));
				return output;
			}

			float4 _Color;

			float4 frag(Vertex_Stage_Output input) : SV_TARGET
			{
				return _Color; // RGBA
			}

			ENDHLSL
		}
	}
	Fallback "Unlit/Color"
	//CustomEditor "ASEMaterialInspector"
}