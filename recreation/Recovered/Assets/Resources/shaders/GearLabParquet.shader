Shader "Hidden/GearLab/Parquet"
{
    Properties
    {
        [HideInInspector] _LeftContact("Left contact", Vector) = (0,0,0,0)
        [HideInInspector] _RightContact("Right contact", Vector) = (0,0,0,0)
        [HideInInspector] _GalleryOrigin("Gallery center", Vector) = (0,0,0,0)
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        CBUFFER_START(UnityPerMaterial)
            float4 _LeftContact, _RightContact, _GalleryOrigin;
        CBUFFER_END
        struct InputVertex { float4 positionOS : POSITION; };
        struct FloorVertex { float4 positionCS : SV_POSITION; float3 world : TEXCOORD0; };
        FloorVertex FloorVert(InputVertex input)
        {
            FloorVertex o;
            o.world = TransformObjectToWorld(input.positionOS.xyz);
            o.positionCS = TransformWorldToHClip(o.world);
            return o;
        }
        ENDHLSL
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex FloorVert
            #pragma fragment FloorFrag
            #pragma target 3.0
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

            float FootShade(float2 world, float4 foot)
            {
                float2 v = world-foot.xy;
                float r2 = dot(v,v);
                return foot.z*(0.36*exp(-114.0*r2)+0.18*exp(-24.0*r2));
            }
            half4 FloorFrag(FloorVertex i) : SV_Target
            {
                float2 p = i.world.xz;
                float2 local = p-_GalleryOrigin.xy;
                float radius = length(local);
                // Board coordinates stay fixed when the camera or the character moves.
                float row = floor(p.y/0.32);
                float2 boards = float2(p.x/2.24+frac(row*0.381),p.y/0.32);
                float2 seam = abs(frac(boards+0.5)-0.5)*float2(2.24,0.32);
                float aa = max(0.0005,max(fwidth(p.x),fwidth(p.y)));
                float joint = 1.0-smoothstep(0.001,0.003+aa,min(seam.x,seam.y));
                float variation = frac(sin(dot(floor(boards),float2(12.41,52.76)))*431.7);
                float detail = 1.0-smoothstep(0.008,0.07,aa);
                float3 floorColor = float3(0.345,0.265,0.292);
                floorColor *= 1.0 + detail*(0.073*(variation-0.5)-0.19*joint);
                // Soft warm center and blue light falling from the gallery windows.
                float windowLight = 0.5+0.5*cos(12.0*atan2(local.x+0.0001,-local.y)+1.759);
                floorColor += float3(0.097,0.082,0.101)*exp(-0.135*radius*radius);
                floorColor += lerp(float3(0.077,0.036,0.014),float3(0.039,0.092,0.174),windowLight)
                              *smoothstep(0.8,5.5,radius);
                floorColor *= 1.0-0.48*smoothstep(5.0,8.45,radius);
                #if defined(_MAIN_LIGHT_SHADOWS_SCREEN)
                    float4 coord = ComputeScreenPos(TransformWorldToHClip(i.world));
                #else
                    float4 coord = TransformWorldToShadowCoord(i.world);
                #endif
                float shadow = 1.0-MainLightRealtimeShadow(coord);
                float contact = max(FootShade(p,_LeftContact),FootShade(p,_RightContact));
                floorColor *= (1.0-shadow*float3(0.27,0.24,0.18))*(1.0-contact);
                return half4(floorColor,1);
            }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode"="DepthOnly" }
            ColorMask 0
            HLSLPROGRAM
            #pragma vertex FloorVert
            #pragma fragment FloorDepth
            half4 FloorDepth(FloorVertex i) : SV_Target { return 0; }
            ENDHLSL
        }
    }
}
