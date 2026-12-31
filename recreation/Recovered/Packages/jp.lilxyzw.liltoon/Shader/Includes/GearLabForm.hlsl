#ifndef GEARLAB_FORM_INCLUDED
#define GEARLAB_FORM_INCLUDED

// xyz = camera-relative key in world coordinates, w = strength. Zero outside GearLab.
float4 _GearLabKey;
// Per renderer material index: skin, face, hair, tagged. Other tagged slots use fabric.
float4 _GearLabSurface;
// Per slot: sheen cutoff, peak, dark fill, fold response. Zero keeps the old response.
float4 _GearLabFabric;
// Signed lobe stretch, native ceiling, native gain, synthetic gain.
float4 _GearLabFinish;
// xyz is a point on the room opening, w is zero in the gallery.
float4 _GearLabWindow;

// Face and body use different light masks but share a single linear-light palette.
// Keep the original pigment in blush, lips and darker complexions. Pale skin
// needs headroom for its warm key colour before the cinema tone mapper.
float3 GearLabComplexion(float3 baseColor, float lit, float bounce, float turn, float level)
{
    #if defined(UNITY_COLORSPACE_GAMMA)
        baseColor = lilSRGBToLinear(max(0.0,baseColor));
    #endif
    float pale = smoothstep(0.32,0.86,min(baseColor.g,baseColor.b));
    float warmth = level*pale;
    float indirect = lerp(0.53,0.29,level);
    float halfTone = lerp(0.64,0.352,level);
    float key = lerp(0.90,0.68,warmth);
    float shade = lerp(indirect,halfTone,bounce)*(1.0-0.12*warmth);
    float exposure = lerp(shade,key,lit);
    exposure *= 1.0 - 0.12*level*turn*(1.0-lit);
    float3 energy = baseColor*exposure;
    float3 weights = float3(0.2126,0.7152,0.0722);
    float3 hue = lerp(float3(0.348,-0.096,-0.075),float3(0.061,-0.010,-0.075),lit);
    // Rose in shade, peach in light. Remove the luminance of the tint so
    // that only the exposure ramp sets the light/dark relationship.
    hue += warmth*lerp(float3(0.150,-0.050,0.008),float3(0.220,-0.050,-0.104),lit);
    float budget = min(dot(energy,weights),min(energy.g,energy.b)*3.0);
    energy += budget*(hue-dot(hue,weights));
    #if defined(UNITY_COLORSPACE_GAMMA)
        energy = lilLinearToSRGB(energy);
    #endif
    return energy;
}

// Geometric normals keep the broad cloth light independent of weave and bump maps.
// Estimate inward bending per metre, so zooming in doesn't change the fold threshold.
float GearLabFold(float3 n, float3 positionWS)
{
    float3 dx = ddx(positionWS);
    float3 dy = ddy(positionWS);
    float kx = dot(ddx(n),dx)/max(dot(dx,dx),1e-10);
    float ky = dot(ddy(n),dy)/max(dot(dy,dy),1e-10);
    return smoothstep(3.0,26.0,-min(kx,ky));
}

float3 GearLabCloth(lilFragData fd, float3 diffuse, float3 n, float facing, float lit, float level)
{
    float front = smoothstep(0.18,0.98,facing);
    float fold = GearLabFold(n,fd.positionWS)*front*_GearLabFabric.w;
    float relief = lerp(0.46,1.36,level);
    bool textile = _GearLabFinish.y>0.0;
    float3 toWindow = _GearLabWindow.xyz-fd.positionWS;
    float3 source = lerp(_GearLabKey.xyz,toWindow*rsqrt(max(dot(toWindow,toWindow),1e-5)),_GearLabWindow.w);
    // A vertical window gives hosiery a long glint. Satin spreads across the fold.
    // Use the real half vector, with a safe fade as the light moves behind the actor.
    float3 sumDir = fd.V + (textile ? source : 0.36*_GearLabKey.xyz);
    float3 h = sumDir*rsqrt(max(dot(sumDir,sumDir),1e-5));
    float spread = max(0.0,1.0-dot(n,h));
    float vertical = min(spread,0.5*(n.y-h.y)*(n.y-h.y));
    float lobe = spread + _GearLabFinish.x*(spread-2.0*vertical);
    float sheen = smoothstep(_GearLabFabric.x,1.0,1.0-lobe);
    // Model the silhouette with broad diffuse light even where sheen is absent.
    float turn = 1.0-lerp(front,textile ? lit : sheen,0.42);
    // Derivatives can jump between adjacent triangles. Keep the fold accent secondary.
    diffuse *= 1.0-relief*(0.14*turn*(1.0-0.55*lit)+0.05*fold);

    // Preserve form on zero-albedo dyes. F9 adjusts contrast, not the textile peak.
    float peak = max(fd.albedo.r,max(fd.albedo.g,fd.albedo.b));
    float dark = 1.0-smoothstep(0.025,0.38,peak);
    float fill = lerp(0.079,0.046,level)+lerp(0.038,0.117,level)*lit;
    float wrap = smoothstep(-0.16,0.86,dot(n,source));
    float direct = wrap*smoothstep(0.02,0.45,dot(sumDir,sumDir));
    if(textile)
    {
        float shapeLight = lit*(0.77+0.23*front);
        fill = lerp(0.074,0.044,level)+lerp(0.073,0.176,level)*shapeLight;
        fill += 0.023*_GearLabWindow.w*wrap*(1.0-0.55*lit);
    }
    float body = dark*_GearLabFabric.z*fill*(0.72+0.28*front);
    float shine = textile ? direct*_GearLabFinish.w*(0.38+0.62*lit) : relief*lit;
    float gloss = sheen*_GearLabFabric.y*shine*(0.32+0.68*dark);
    float3 light = body*float3(0.95,0.93,1.07)+gloss*float3(0.96,0.98,1.04);
    return diffuse+light*(1.0-0.22*fold)*saturate(1.0-peak);
}

// Apply a single soft ceiling to the combined positive RGB increment of reflection
// and both MatCaps. Retain negative blend terms, tint, and mapped metal details.
float3 GearLabLimitCloth(float3 before, float3 after, float metal)
{
    float3 gain = max(after-before,0.0);
    float peak = max(gain.x,max(gain.y,gain.z));
    float scale = _GearLabFinish.z/(1.0+peak*_GearLabFinish.z/max(_GearLabFinish.y,0.001));
    return after-gain*((1.0-scale)*(1.0-saturate(metal)));
}

float3 GearLabDiffuse(lilFragData fd)
{
    float skin = _GearLabSurface.x;
    float face = _GearLabSurface.y;
    float hair = _GearLabSurface.z;
    float warm = skin + face;
    float fabric = 1.0 - warm - hair;
    float3 baseColor = fd.albedo;
    float3 original = fd.col.rgb;
    // Separate broad diffuse lighting from textile normal maps and specular detail.
    float3 n = fd.origN * (dot(fd.origN,fd.N)<0.0 ? -1.0 : 1.0);
    float facing = abs(dot(n,fd.V));
    float side = dot(n,_GearLabKey.xyz);
    float occlusion = 1.0 - saturate(fd.attenuation);
    // Shift the terminator into the visible hemisphere instead of darkening a thin rim.
    // Keep face and hair boundaries soft. Fabric receives less of the shift.
    float level = saturate(2.0*_GearLabKey.w-1.0);
    float shape = level*(skin+0.50*face+0.68*fabric);
    float strength = 0.82+0.18*shape;
    float light = side + 0.28*face;
    float shift = 0.31*shape;
    float feather = 0.18 + 0.08*fabric + 0.15*face - 0.058*shape + min(fwidth(light)*0.7,0.20);
    float cel = smoothstep(0.15-feather,0.15+feather,light-shift);
    float broad = smoothstep(-0.48,0.80,light-0.54*shift);
    float lit = lerp(broad,cel,0.44 + 0.16*hair - 0.19*fabric + 0.22*shape);
    // Group the skin into broad painted tones. Keep the face transition
    // gentler and apply the actual cast shadow only once, below.
    lit = lerp(lit,smoothstep(0.16,0.86,lit),level*(0.54*skin+0.28*face));
    // Projected shadow caps direct light, so overlapping shadows cannot double the tint.
    float visibility = 1.0-occlusion*(0.78*skin+0.20*face+0.45*hair+0.58*fabric);
    lit = min(lit,visibility);
    float bounce = smoothstep(-0.82,-0.06,light-0.50*shift);
    float edge = 1.0-smoothstep(0.03,0.42,facing);

    float turn = 1.0-smoothstep(0.12,0.84,facing);
    float3 painted;
    if (warm>0.5)
    {
        painted = GearLabComplexion(baseColor,lit,bounce,turn,level);
    }
    else
    {
        float3 bright = float3(0.925,0.915,0.944);
        float3 shade = lerp(float3(0.713,0.703,0.802),float3(0.56,0.56,0.69),shape);
        float3 deep = lerp(float3(0.540,0.530,0.662),float3(0.41,0.41,0.55),shape);
        float3 ramp = lerp(bright,lerp(deep,shade,bounce),strength*(1.0-lit));
        painted = baseColor*ramp*(1.0-shape*(1.0-lit)*0.065*turn);
    }
    float3 diffuse = lerp(painted,original,0.17+0.10*hair);
    float value = dot(baseColor,float3(0.2126,0.7152,0.0722));
    float dark = 1.0-smoothstep(0.04,0.33,value);
    if (fabric>0.5 && _GearLabFabric.w>0.0)
        diffuse = GearLabCloth(fd,diffuse,n,facing,lit,level);
    else
        diffuse += (fabric+hair)*dark*float3(0.094,0.087,0.125)*(0.32+0.77*broad);

    // Peach bounce on curved skin and a restrained cool window reflection on the other side.
    float across = dot(n,fd.cameraRight);
    diffuse += skin*baseColor*float3(0.043,0.022,0.013)*edge*(1.0-lit);
    diffuse += float3(0.055,0.076,0.115)*edge*smoothstep(0.13,0.84,across)*(1.0-0.7*warm);
    float band = abs(dot(n,fd.cameraUp) - 0.39);
    float arc = 1.0-smoothstep(0.032,0.145+min(fwidth(band),0.10),band);
    diffuse += hair*arc*float3(0.137,0.133,0.160)*broad*smoothstep(0.20,0.60,facing);
    return max(0.0,diffuse);
}

// Compress only the positive contribution from reflections and MatCaps, preserving hue.
float3 GearLabHighlights(float3 beforeGloss, float3 afterGloss, float metallic, float compression)
{
    float3 gain = max(afterGloss-beforeGloss,0.0);
    float peak = max(gain.x,max(gain.y,gain.z));
    float protect = max(saturate(metallic),_GearLabSurface.y);
    float amount = (1.0-protect)*compression*(1.0-0.48*_GearLabSurface.z);
    return afterGloss - gain*(amount*peak/(0.21+peak));
}
#endif
