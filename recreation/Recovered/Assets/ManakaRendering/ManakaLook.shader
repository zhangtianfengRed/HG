Shader "Hidden/Manaka/Look"
{
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            ZTest Always ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_fragment _ _GBUFFER_NORMALS_OCT
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.core/Runtime/Utilities/Blit.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareNormalsTexture.hlsl"
            float4 _Look;
            float _VignetteStrength;

            float DistanceAt(float2 uv)
            {
                float z = SampleSceneDepth(uv);
                return unity_OrthoParams.w > 0.5 ? LinearDepthToEyeDepth(z) : LinearEyeDepth(z, _ZBufferParams);
            }

            float Edge(float2 uv, float d, float3 n)
            {
                float3 delta = SampleSceneNormals(uv) - n;
                float depthEdge = smoothstep(.004, .024, abs(DistanceAt(uv) - d) / max(.25, d));
                return max(depthEdge, .6 * smoothstep(.22, 1.1, dot(delta, delta)));
            }

            half4 Frag(Varyings input) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                float2 uv = input.texcoord;
                half4 pixel = SAMPLE_TEXTURE2D_X(_BlitTexture, sampler_LinearClamp, uv);
                float d = DistanceAt(uv);
                float3 n = SampleSceneNormals(uv);
                float2 stepUV = _Look.y / _ScaledScreenParams.xy;
                float e = max(max(Edge(uv+stepUV.x*float2(1,0),d,n), Edge(uv-stepUV.x*float2(1,0),d,n)),
                              max(Edge(uv+stepUV.y*float2(0,1),d,n), Edge(uv-stepUV.y*float2(0,1),d,n)));
                float3 rgb = (pixel.rgb - .5) * _Look.z + .5;
                rgb = lerp(dot(rgb, float3(.2126,.7152,.0722)).xxx, rgb, _Look.w);
                float2 r = (uv - .5) * 2;
                rgb *= (1 - _VignetteStrength * smoothstep(.35, 2, dot(r,r))) * (1 - _Look.x * e);
                return half4(max(rgb,0), pixel.a);
            }
            ENDHLSL
        }
    }
}
