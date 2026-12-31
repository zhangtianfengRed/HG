Shader "Hidden/GearLab/Gallery"
{
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
        Cull Off
        ZWrite On
        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        struct Attributes { float4 positionOS : POSITION; float2 uv : TEXCOORD0; };
        struct Varyings { float4 positionCS : SV_POSITION; float2 uv : TEXCOORD0; };
        Varyings Vert(Attributes v)
        {
            Varyings o;
            o.positionCS = TransformObjectToHClip(v.positionOS.xyz);
            o.uv = v.uv;
            return o;
        }
        ENDHLSL
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma target 3.0

            float Band(float d, float w, float aa)
            {
                return 1.0 - smoothstep(w-aa, w+aa, abs(d));
            }
            half4 Frag(Varyings input) : SV_Target
            {
                float2 uv = input.uv;
                float x = (frac(uv.x)-0.5)*4.4;
                float y = uv.y;
                float u = abs(x);
                float aa = max(0.001, max(fwidth(uv.x)*4.4, fwidth(y))*0.65);
                float3 wood = float3(0.145,0.107,0.164);
                float3 brass = float3(0.58,0.39,0.24);
                float3 wall = lerp(wood,float3(0.36,0.29,0.36),smoothstep(0.65,0.78,y));
                wall *= 0.74 + 0.26*smoothstep(0.0,1.9,y);
                wall *= 1.0 - 0.23*Band(u-2.2,0.19,aa);
                wall = lerp(wall,wood,Band(y-0.72,0.06,aa)+Band(y-4.38,0.085,aa));
                wall = lerp(wall,brass,0.6*max(Band(u-2.06,0.014,aa),Band(y-0.77,0.012,aa)));
                float panel = max(abs(frac(uv.x*4.0)-0.5)-0.416,abs(y-0.37)-0.241);
                wall += float3(0.079,0.052,0.055)*Band(panel,0.011,aa);

                // Recessed arched windows with a separate sill and radial fanlight.
                float2 arch = float2(x,max(y-2.85,0.0));
                float d = max(length(arch)-0.94,1.01-y);
                wall *= 1.0 - 0.32*exp(-max(d,0.0)*5.0);
                wall = lerp(wall,wood,Band(d-0.052,0.096,aa));
                wall = lerp(wall,brass,Band(d-0.105,0.012,aa)*0.67);
                wall = lerp(wall,wood,Band(y-0.92,0.067,aa)*Band(x,1.19,aa));
                float3 sky = lerp(float3(0.56,0.63,0.86),float3(0.19,0.31,0.57),smoothstep(1.0,3.9,y));
                float skyline = 1.35 + 0.34*frac(sin(floor(uv.x*21.0)*13.17)*714.3);
                sky *= 0.78 + 0.22*smoothstep(skyline-0.07,skyline+0.07,y);
                float vertical = min(u,abs(u-0.47));
                float fan = min(u,abs(u-arch.y)*0.7071);
                float bars = Band(y>2.85 ? fan : vertical,0.019,aa);
                bars = max(bars,Band(y-2.85,0.037,aa));
                bars = max(bars,Band(y-1.94,0.022,aa));
                sky = lerp(sky,float3(0.15,0.16,0.24),bars);
                float3 color = lerp(wall,sky,1.0-smoothstep(-aa,aa,d));

                // Amber sconces. Only the glass core should drive the bloom above threshold.
                float2 s = float2(u-1.64,y-2.06);
                float halo = exp(-dot(s,s)*3.2);
                color += float3(0.36,0.155,0.054)*halo;
                color = lerp(color,wood,Band(s.x,0.029,aa)*Band(s.y+0.21,0.16,aa));
                float glass = max(abs(s.x)-0.086-s.y*0.24,abs(s.y)-0.132);
                color = lerp(color,float3(2.48,1.48,0.72),1.0-smoothstep(-aa,aa,glass));
                color = lerp(color,brass,Band(s.x,0.144,aa)*Band(s.y-0.14,0.019,aa));
                float beam = x+(2.9-y)*0.33;
                float haze = Band(beam,0.68,0.41)*Band(x,1.58,0.49)*Band(y-2.3,1.29,0.95);
                color += float3(0.064,0.112,0.19)*haze*(0.6+0.4*Band(beam-0.28,0.1,0.09));
                return half4(color,1);
            }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode"="DepthOnly" }
            ColorMask 0
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment DepthFrag
            half4 DepthFrag(Varyings input) : SV_Target { return 0; }
            ENDHLSL
        }
    }
}
