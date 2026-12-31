Shader "Hidden/GearLab/Interior"
{
    Properties
    {
        [NoScaleOffset] _BaseMap("Room atlas", 2D) = "white" {}
        [HideInInspector] _Furnishing("Furniture atlas", Float) = 0
        [HideInInspector] _RoomOrigin("Floor mark", Vector) = (0,0,0,0)
        [HideInInspector] _RoomView("Towards lens", Vector) = (0,0,1,0)
        [HideInInspector] _LeftContact("Left contact", Vector) = (0,0,0,0)
        [HideInInspector] _RightContact("Right contact", Vector) = (0,0,0,0)
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
        // Per inspection camera. Zero outside the GearLab house view.
        float4 _GearRoomFade;    // strongest fade depth, end of near fade, foot plane, farthest joint
        float4 _GearRoomBounds;  // min/max camera ray slopes
        float4 _GearRoomPose[11]; // xy slope, reciprocal depth, projected radius
        CBUFFER_START(UnityPerMaterial)
            float4 _RoomOrigin, _RoomView, _LeftContact, _RightContact;
            float _Furnishing;
        CBUFFER_END
        TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
        struct RoomInput
        {
            float4 positionOS : POSITION;
            float3 normalOS : NORMAL;
            float2 uv : TEXCOORD0;
        };
        struct RoomVertex
        {
            float4 positionCS : SV_POSITION;
            float3 world : TEXCOORD0;
            float3 normal : TEXCOORD1;
            float2 uv : TEXCOORD2;
            float3 room : TEXCOORD3;
        };
        RoomVertex RoomVert(RoomInput v)
        {
            RoomVertex o;
            o.world = TransformObjectToWorld(v.positionOS.xyz);
            o.positionCS = TransformWorldToHClip(o.world);
            o.normal = TransformObjectToWorldNormal(v.normalOS);
            o.uv = v.uv;
            o.room = v.positionOS.xyz;
            return o;
        }
        float SegmentFade(float2 ray, float depth, float4 a, float4 b)
        {
            if (a.z <= 0 || b.z <= 0) return 0;
            float2 axis = b.xy-a.xy;
            float t = saturate(dot(ray-a.xy,axis)/max(dot(axis,axis),1e-8));
            float4 p = lerp(a,b,t);
            float2 delta = ray-p.xy;
            float radial = 1.0-smoothstep(0.45,1.0,length(delta)/p.w);
            // Interpolate inverse depth along each limb. A wall behind the
            // subject must remain visible even if it covers the same pixels.
            return radial*smoothstep(0.015,0.16,rcp(p.z)-depth);
        }
        float RoomFade(float3 world)
        {
            if (_GearRoomFade.w <= 0) return 0;
            float3 v = TransformWorldToView(world);
            float depth = -v.z;
            // A surface crossing the near plane can cover the lens at any
            // screen coordinate, including well outside the character.
            float lens = 1.0-smoothstep(_GearRoomFade.x,_GearRoomFade.y,depth);
            if (lens >= 1.0 || depth >= _GearRoomFade.w || world.y <= _GearRoomFade.z) return lens;
            float2 ray = v.xy/max(depth,1e-5);
            if (any(ray < _GearRoomBounds.xy) || any(ray > _GearRoomBounds.zw)) return lens;
            float f = SegmentFade(ray,depth,_GearRoomPose[0],_GearRoomPose[1]);
            f=max(f,SegmentFade(ray,depth,_GearRoomPose[1],_GearRoomPose[2]));
            f=max(f,SegmentFade(ray,depth,_GearRoomPose[2],_GearRoomPose[3]));
            f=max(f,SegmentFade(ray,depth,_GearRoomPose[3],_GearRoomPose[4]));
            f=max(f,SegmentFade(ray,depth,_GearRoomPose[2],_GearRoomPose[5]));
            f=max(f,SegmentFade(ray,depth,_GearRoomPose[5],_GearRoomPose[6]));
            f=max(f,SegmentFade(ray,depth,_GearRoomPose[1],_GearRoomPose[7]));
            f=max(f,SegmentFade(ray,depth,_GearRoomPose[7],_GearRoomPose[8]));
            f=max(f,SegmentFade(ray,depth,_GearRoomPose[1],_GearRoomPose[9]));
            f=max(f,SegmentFade(ray,depth,_GearRoomPose[9],_GearRoomPose[10]));
            return max(lens,f*smoothstep(0.0,0.09,world.y-_GearRoomFade.z));
        }

            float FootShade(float2 world, float4 foot)
            {
                float2 v = world - foot.xy;
                float r2 = dot(v,v);
                return foot.z * (0.36*exp(-114.0*r2) + 0.18*exp(-24.0*r2));
            }
            // The reused furnishings share 408 px cells in the 2048 atlas. Preserve
            // printed patterns, suppress photographic grain on oak and appliances.
            float3 FurnitureColor(float3 rgb, float2 uv, float3 room)
            {
                float2 tile = floor(float2(uv.x,1-uv.y)*(2048.0/408.0));
                float id = tile.y*5.0+tile.x;
                float value = dot(rgb,float3(0.25,0.63,0.12));
                float3 c = lerp(rgb,value.xxx,0.16);
                if(id==0.0)
                    c = float3(0.615,0.415,0.355) + (value-0.52)*0.21;
                else if(id==1.0)
                    c = float3(0.225,0.34,0.48) + (value-0.16)*0.28;
                else if(id==2.0 || id==17.0)
                    c = lerp(float3(0.61,0.36,0.36),float3(0.91,0.81,0.74),smoothstep(0.34,0.75,value)*0.82+value*0.18);
                else if(id==3.0)
                    c = lerp(c,float3(0.69,0.49,0.405),0.59);
                else if(id==18.0)
                    c = float3(0.68,0.395,0.405) + (value-0.25)*0.26;
                else if(id==7.0 || id==10.0)
                {
                    float stripe = abs(frac(room.x*0.74-room.y*0.32)-0.45);
                    float sheen = 1.0-smoothstep(0.12,0.14,stripe);
                    c = lerp(float3(0.22,0.23,0.32),float3(0.65,0.72,0.81),smoothstep(0.08,0.39,value));
                    c += 0.08*value + sheen*0.052;
                    if(id==7.0 && room.z<6.41)
                    {
                        // A small paper shopping list pinned on the refrigerator door.
                        float2 q=room.xy-float2(-1.36,1.72);
                        q+=float2(q.y,-q.x)*0.11;
                        float note=1.0-smoothstep(-0.004,0.004,max(abs(q.x)-0.08,abs(q.y)-0.106));
                        float rule=step(abs(q.x),0.055)*step(abs(q.y+0.018),0.052)*step(frac(q.y*35.0),0.2);
                        c=lerp(c,float3(1.0,0.92,0.71)-0.27*rule,note);
                        c=lerp(c,float3(0.95,0.36,0.32),1.0-smoothstep(0.014,0.022,length(q-float2(0,0.088))));
                    }
                }
                else if(id==5.0) c = lerp(c,float3(1.0,0.92,0.87),0.58);
                return c;
            }
            half4 RoomColor(RoomVertex i)
            {
                float3 n = normalize(i.normal);
                float4 paint = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv);
                float3 p = i.world - _RoomOrigin.xyz;
                // The studio key follows the camera. Keep window light in house space.
                // Paint alpha selects baked surfaces, shared swatches or light sources.
                float luminous = (1.0-_Furnishing)*step(0.8,paint.a);
                float loose = max(_Furnishing,step(0.25,paint.a)-luminous);
                float3 color = paint.rgb;
                if(loose>0.5)
                {
                    if(_Furnishing>0.5) color=FurnitureColor(color,i.uv,i.room);
                    float3 localN=TransformWorldToObjectDir(n);
                    float side=i.room.x<0.0 ? -1.0 : 1.0;
                    float rear=i.room.z>3.6 ? 1.0 : -1.0;
                    float facing=dot(localN,float3(side*0.56,0.69,rear*0.46));
                    float key=smoothstep(0.05,0.21,facing);
                    float3 tint=lerp(float3(0.63,0.65,0.83),float3(0.97,0.91,0.91),key);
                    tint+=smoothstep(0.56,0.68,facing)*float3(0.105,0.085,0.055);
                    float edge=1.0-saturate(dot(n,GetWorldSpaceNormalizeViewDir(i.world)));
                    color=color*tint+float3(0.028,0.023,0.044);
                    color*=1.0-0.22*smoothstep(0.78,0.96,edge);
                    color+=float3(0.095,0.073,0.062)*smoothstep(0.6,0.76,edge)*key;
                    color*=0.78+0.22*smoothstep(0.0,0.34,p.y);
                }
                color+=luminous*paint.rgb*paint.rgb*0.26;
                #if defined(_MAIN_LIGHT_SHADOWS_SCREEN)
                    float4 coord = ComputeScreenPos(TransformWorldToHClip(i.world));
                #else
                    float4 coord = TransformWorldToShadowCoord(i.world);
                #endif
                float shadow = 1.0 - MainLightRealtimeShadow(coord);
                float ground = saturate(n.y) * (1.0-smoothstep(0.025,0.12,abs(p.y)));
                float contact = max(FootShade(i.world.xz,_LeftContact),FootShade(i.world.xz,_RightContact));
                color *= (1.0-shadow*float3(0.31,0.28,0.18)*(1.0-luminous))*(1.0-ground*contact);
                // Reduce contrast behind the focus plane, keeping the figure crisp.
                float air = smoothstep(0.45,4.2,-dot(p.xz,_RoomView.xz));
                color = lerp(color,float3(0.48,0.49,0.68),air*0.15);
                return half4(color*float3(0.925,0.915,0.962)+float3(0.012,0.011,0.024),1);
            }
        ENDHLSL
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex RoomVert
            #pragma fragment RoomFrag
            #pragma target 3.0
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            half4 RoomFrag(RoomVertex i) : SV_Target
            {
                clip(0.0001-RoomFade(i.world));
                return RoomColor(i);
            }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode"="DepthOnly" }
            ColorMask 0
            HLSLPROGRAM
            #pragma vertex RoomVert
            #pragma fragment RoomDepth
            #pragma target 3.0
            half4 RoomDepth(RoomVertex i) : SV_Target
            {
                clip(0.0001-RoomFade(i.world));
                return 0;
            }
            ENDHLSL
        }
        Pass
        {
            // No RoomFade here. A moving fade boundary must never become a contour.
            Tags { "LightMode"="GearRoomDepth" }
            ColorMask 0
            ZWrite On
            HLSLPROGRAM
            #pragma vertex RoomVert
            #pragma fragment RoomFullDepth
            #pragma target 3.0
            half4 RoomFullDepth(RoomVertex i) : SV_Target { return 0; }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode"="GearRoomFade" }
            ZWrite Off
            ZTest LEqual
            Blend SrcAlpha OneMinusSrcAlpha, Zero One
            HLSLPROGRAM
            #pragma vertex RoomVert
            #pragma fragment RoomOverlay
            #pragma target 3.5
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            TEXTURE2D_X_FLOAT(_GearRoomDepth);
            float RoomInvDepth(int2 pixel)
            {
                float raw = LOAD_TEXTURE2D_X(_GearRoomDepth,pixel).r;
                return raw*_ZBufferParams.z + _ZBufferParams.w;
            }
            float RoomContour(int2 pixel, int width, float invZ)
            {
                // Inverse eye depth is affine on a plane. Opposite taps cancel
                // its slope and leave the near side of a real depth step.
                int2 span = min(width,min(pixel,int2(GetScaledScreenParams().xy)-1-pixel));
                int2 dx = int2(span.x,0), dy = int2(0,span.y);
                float x = RoomInvDepth(pixel-dx)+RoomInvDepth(pixel+dx);
                float y = RoomInvDepth(pixel-dy)+RoomInvDepth(pixel+dy);
                float gap = (2.0*invZ-min(x,y))/(invZ*invZ);
                return smoothstep(0.003,0.018,gap);
            }
            half4 RoomOverlay(RoomVertex i) : SV_Target
            {
                float f=RoomFade(i.world);
                clip(f-0.0001);
                int2 pixel=int2(i.positionCS.xy);
                float invZ=RoomInvDepth(pixel);
                // Composite only the nearest surface. Several walls and the
                // two sides of a door must not build up an opaque stack.
                float z=rcp(invZ);
                clip(z+max(0.0003,0.00025*z)+TransformWorldToView(i.world).z);
                int width=max(1,(int)round(GetScaledScreenParams().y/720.0));
                float ink=RoomContour(pixel,width,invZ);
                float rim=saturate(RoomContour(pixel,2*width,invZ)-ink);
                float3 color=RoomColor(i).rgb;
                color=lerp(color,float3(0.82,0.72,0.63),0.62*rim*f);
                color=lerp(color,float3(0.036,0.021,0.057),0.88*ink*f);
                float opacity=0.18+0.60*ink+0.22*rim;
                return half4(color,lerp(1.0,opacity,f));
            }
            ENDHLSL
        }
    }
}
