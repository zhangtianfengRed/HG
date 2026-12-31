"""Static checks only. Run with the project's validation Python and -B."""
from pathlib import Path
import collections, hashlib, json, math, re, sys
import tree_sitter as ts
import tree_sitter_c_sharp as cs

here = Path(__file__).resolve().parent
root = here.parents[2]
assets = root / 'recreation/Recovered/Assets'
urp = assets.parent / 'Library/PackageCache/com.unity.render-pipelines.universal@14.0.12'
render = assets / 'ManakaRendering'
read = lambda path: path.read_text(encoding='utf-8-sig')
parse = ts.Parser(ts.Language(cs.language()))
lab = assets / 'Restored/GearLab.cs'
actor = assets / 'Restored/SourceWardrobeActor.cs'
wardrobe = assets / 'Restored/SourceWardrobe.cs'
look = render / 'GearLabLook.cs'
cinema = render / 'GearLabCinema.cs'
for path in [lab, actor, wardrobe, look, cinema]:
    assert not parse.parse(path.read_bytes()).root_node.has_error, path
    assert Path(str(path)+'.meta').is_file()
assert 'KeyCode.F8' in read(lab)
assert read(lab).index('view.transform.LookAt(center)') < read(lab).index('studioLook.Frame(center,focus,')
assert 'volume.sharedProfile=enable ? cinema.Profile : profile' in read(look)
assert 'SetCinema(false)' in read(look) and 'sun.transform.rotation=dayDirection' in read(look)
assert 'studio.isActiveAndEnabled && outline<=0' in read(render/'ManakaLookFeature.cs')
assert 'outline: 0' in read(render/'ManakaRenderer.asset')
assert 'm_RequireDepthTexture: 1' in read(render/'ManakaURP.asset')
for effect, fields in [('Bloom','threshold intensity scatter highQualityFiltering'),
                       ('DepthOfField','mode focusDistance aperture focalLength')]:
    src = read(urp/'Runtime/Overrides'/(effect+'.cs'))
    for field in fields.split():
        assert re.search(r'public \w+Parameter '+field+r'\s*=',src), field
assert 'DepthOfFieldMode.Bokeh' in read(cinema)
assert 'camera.WorldToViewportPoint(focus)' in read(cinema)
print('C# syntax, late focus order, profile switch, URP 14 override fields and depth texture OK')

stream = assets / 'StreamingAssets'
cast = stream/'HypnoCast'
actors = [(cast/'Native'/(a['id']+'.json'),a['face']) for a in json.loads(read(cast/'cast.json'))['actors']]
actors += [(stream/name/'Native/rig.json','face') for name in ['HypnoWorker','Roxanne']]
fallback = []
for path, face in actors:
    rig = json.loads(read(path))
    drives = collections.Counter(j.get('drive') for j in rig['joints'])
    assert drives['Head']==1, path
    assert any(p['id']==face for p in rig['parts']),path
    if not (drives['LeftEye'] and drives['RightEye']):
        fallback.append(path.relative_to(stream).as_posix())
print(len(actors),'native profiles,',len(actors)-len(fallback),'eye pairs, face-center fallback:',', '.join(fallback))

shader = assets/'Resources/shaders/GearLabGallery.shader'
assert 'Resources.Load<GameObject>("GearLabCinema")' in read(cinema)
gallery=read(assets/'Resources/GearLabCinema.prefab')
def guid(path): return re.search(r'^guid: (\w+)',read(Path(str(path)+'.meta')),re.M)[1]
assert guid(render/'GearLabTwilight.mat') in gallery and guid(shader) in read(render/'GearLabTwilight.mat')
assert guid(render/'GearLabGallery.asset') in gallery
source = read(shader)
assert source.count('{')==source.count('}') and source.count('ENDHLSL')==3
assert 'UniversalForward' in source and 'DepthOnly' in source
assert (urp/'ShaderLibrary/Core.hlsl').is_file()
for path in [shader,cinema]:
    assert re.search(r'^guid: [a-f0-9]{32}$',read(Path(str(path)+'.meta')),re.M)
assert 'const int Layer=30;' in read(assets/'Restored/MissionsPreview.cs') and 'm_Layer: 30\n  m_Name: "Gallery"' in gallery
mesh=read(render/'GearLabGallery.asset')
n=int(re.search(r'indexCount: (\d+)',mesh)[1])//6
radius=float(re.search(r'm_Extent: {x: ([0-9.]+)',mesh)[1])
orbit = float(re.search(r'distance-Input.*?,1\.2f,(\d+)f',read(lab))[1])
assert radius*math.cos(math.pi/n)>orbit
print('Gallery resource, shader pass declarations, preview layer and orbit clearance OK')

includes = assets.parent/'Packages/jp.lilxyzw.liltoon/Shader/Includes'
forward = read(includes/'lil_pass_forward_normal.hlsl')
form = read(includes/'GearLabForm.hlsl')
assert 'KeyCode.F9' in read(lab) and 'studioLook.CycleForm()' in read(lab)
assert 'GearLabLook.SetSurface(x.node,x.values,role)' in read(wardrobe)
assert 'r.GetPropertyBlock(block,i)' in read(look)
for event, handler in [('beginCameraRendering','BeginView'),('endCameraRendering','EndView')]:
    for op in ('+=','-='):
        assert event+op+handler in read(look)
for name in ['_GearLabSurface','_GearLabKey']:
    assert 'float4 '+name+';' in form and 'PropertyToID("'+name+'")' in read(look)
assert '#include "GearLabForm.hlsl"' in forward
assert forward.index('fd.albedo * _LightMaxLimit') < forward.index('fd.col.rgb = GearLabDiffuse(fd)') < forward.index('BEFORE_RIMSHADE')
assert 'fd.col.a' not in form and 'clip(' not in form and 'discard' not in form
assert form.count('{')==form.count('}') and form.count('(')==form.count(')')
struct = read(includes/'lil_common.hlsl').split('struct lilFragData')[1].split('};')[0]
for name in set(re.findall(r'fd\.(\w+)',form)):
    assert re.search(r'\b'+name+r'\s*;',struct), name
print('Form include order, lilFragData fields, camera callbacks, role tags, RGB-only hook OK')

# Check the actual profile coefficients at the center of a matte white test patch,
# without AO, derivatives, specular effects or color grading. Not a rendered result.
def palette(name,index):
    line=next(line for line in form.splitlines() if 'float3 '+name+' = ' in line)
    return [float(n) for n in re.findall(r'float3\(([^)]+)\)',line)[index].split(',')]
def smooth(a,b,x):
    t=max(0,min(1,(x-a)/(b-a)))
    return t*t*(3-2*t)
assert 'Standard=60,Strong=90' in read(look) and 'FormLevel<0' in read(look)
assert 'studioLook.DrawFormLevel()' in read(lab) and 'GUILayout.HorizontalSlider(FormLevel,0f,100f)' in read(look)
assert '.5f+.005f*FormLevel' in read(look) and 'saturate(2.0*_GearLabKey.w-1.0)' in form
assert 'lerp(painted,original,0.17+0.10*hair)' in form
assert 'level*(skin+0.50*face+0.68*fabric)' in form and '0.31*shape' in form
assert 'smoothstep(0.16,0.86,lit),level*(0.54*skin+0.28*face)' in form
assert '0.44 + 0.16*hair - 0.19*fabric + 0.22*shape' in form
assert '0.18 + 0.08*fabric + 0.15*face - 0.058*shape' in form
assert 'light-0.54*shift' in form and 'light-0.50*shift' in form
assert 'lit = min(lit,visibility)' in form and 'GearLabComplexion(baseColor,lit,bounce,turn,level)' in form
assert 'lerp(0.53,0.29,level)' in form and 'lerp(0.64,0.352,level)' in form and 'lerp(shade,key,lit)' in form
assert 'lerp(indirect,halfTone,bounce)*(1.0-0.12*warmth)' in form
assert 'lerp(0.90,0.68,warmth)' in form and 'smoothstep(0.32,0.86,min(baseColor.g,baseColor.b))' in form
assert 'lilSRGBToLinear(' in form and 'lilLinearToSRGB(' in form
assert 'energy += budget*(hue-dot(hue,weights))' in form
mix=lambda a,b,t:a+(b-a)*t
weights=palette('weights',0)
def luma(c):return sum(v*w for v,w in zip(c,weights))
def tint(energy,lit,warmth):
    hue=[mix(a,b,lit) for a,b in zip(palette('hue',0),palette('hue',1))]
    rose,peach=[list(map(float,x.split(','))) for x in re.findall(r'float3\(([^)]+)\)',form.split('hue += warmth')[1].split(';')[0])]
    hue=[h+warmth*mix(a,b,lit) for h,a,b in zip(hue,rose,peach)]
    budget=min(luma(energy),min(energy[1:])*3)
    out=[v+budget*(h-luma(hue)) for v,h in zip(energy,hue)]
    assert min(out)>=0 and abs(luma(energy)-luma(out))<1e-6
    return out
for color in [(1,.66,.51),(.2,.09,.045),(0,0,0),(1,.01,0)]:
    for mask in range(101):
        for warmth in (0,.6,.9,1):tint(color,mask/100,warmth)
print('Linear skin tint preserves ramp luminance before gamma conversion, 1616 samples OK')
rgb=list(zip(palette('deep',0),palette('shade',0),palette('bright',0),palette('deep',1),palette('shade',1)))
for skin in (True,False):
    def sample(x,amount,facing=1,occlusion=0):
        shape=amount*(1 if skin else .68)
        strength=.82+.18*shape
        shift=.31*shape
        feather=(.18 if skin else .26)-.058*shape
        cel=smooth(.15-feather,.15+feather,x-shift)
        broad=smooth(-.48,.80,x-.54*shift)
        lit=broad+(cel-broad)*((.44 if skin else .25)+.22*shape)
        if skin:lit=mix(lit,smooth(.16,.86,lit),amount*.54)
        lit=min(lit,1-occlusion*(.78 if skin else .58))
        bounce=smooth(-.82,-.06,x-.50*shift)
        turn=1-smooth(.12,.84,facing)
        if skin:
            base=mix(mix(.53,.29,amount),mix(.64,.352,amount),bounce)*(1-.12*amount)
            exposure=mix(base,mix(.90,.68,amount),lit)*(1-.12*amount*turn*(1-lit))
            return [255*(.17+.83*min(1,1.055*c**(1/2.4)-.055)) for c in tint([exposure]*3,lit,amount)]
        curve=1-shape*(1-lit)*.065*turn
        values=[]
        for a,b,c,d,e in rgb:
            a+=shape*(d-a)
            b+=shape*(e-b)
            values.append(255*(.17+.83*curve*(c+strength*(1-lit)*(a+(b-a)*bounce-c))))
        return values
    for amount in (0,.6,.9,1):
        samples=[sample(i/100,amount) for i in range(-100,101)]
        assert all(0<=a<=b+1e-6 and b<=255 and b-a<4 for p,q in zip(samples,samples[1:]) for a,b in zip(p,q))
        if skin:assert max(r-g for r,g,b in samples)<43
        print('Unit albedo, pre-grade', 'skin' if skin else 'fabric', amount,
              'dark to light',[[round(v) for v in samples[i]] for i in (0,100,200)])
    # Width of the region at least 25 green-channel levels below the lit side.
    # Orthographic unit cylinder, key at 23 degrees elevation and 34 degrees azimuth.
    widths=[]
    for amount in (0,.6,.9):
        elev,yaw=map(math.radians,(23,34))
        profile=[]
        for j in range(1000):
            u=(j+.5)/500-1
            z=math.sqrt(1-u*u)
            x=math.cos(elev)*(z*math.cos(yaw)-u*math.sin(yaw))
            profile.append(sample(x,amount,z)[1])
        widths.append(round(sum(v<=max(profile)-25 for v in profile)/10,1))
        assert sample(.75,amount,.8,1)[1]<sample(.75,amount,.8,0)[1]
        assert sample(-.85,amount,.8,1)==sample(-.85,amount,.8,0)
    print('Cylinder diffuse shaded width %, 0/60/90',widths)
    assert widths[0]<widths[1]<widths[2]
    if skin:assert 15<widths[1]<widths[2]<45
assert forward.index('gearLabBeforeGloss =')<forward.index('OVERRIDE_REFLECTION')<forward.index('GearLabHighlights(gearLabBeforeGloss')<forward.index('gearLabBeforeCap =')<forward.index('OVERRIDE_MATCAP_2ND')<forward.index('GearLabHighlights(gearLabBeforeCap')<forward.index('BEFORE_EMISSION_1ST')
assert 'float3 gain = max(afterGloss-beforeGloss,0.0)' in form
for metal,compression in [(0,.71),(0,.84),(1,.71),(1,.84)]:
    values=[p*(1-compression*(1-metal)*p/(.21+p)) for p in [0,.01,.1,.5,1,2,8]]
    assert values==sorted(values) and (values[-1]==8 if metal else 0<values[-1]<4)
floor=assets/'Resources/shaders/GearLabParquet.shader'
assert Path(str(floor)+'.meta').is_file()
assert 'Resources.Load<Shader>("shaders/GearLabParquet")' in read(cinema)
for key in ('_LeftContact','_RightContact','_GalleryOrigin'):
    assert key in read(floor) and key in read(cinema)
for key in ('MainLightRealtimeShadow','TransformWorldToShadowCoord'):
    assert key in read(floor) and key in read(urp/'ShaderLibrary/Shadows.hlsl')
assert read(cinema).count('sharedMaterial=originalFloor')==2
assert 'stage.Find("Floor")' in read(cinema) and 'Node("Floor",stage.transform)' in read(assets/'Restored/MissionsPreview.cs')
assert 'Quaternion.Euler(53f,34f,0)' in read(cinema) and 'Quaternion.Euler(23f,34f,0)' in read(cinema)
assert 'Mathf.InverseLerp(.09f,.30f,height)' in read(cinema)
assert [round(1-smooth(.09,.30,h),2) for h in (.05,.195,.30)]==[1,.5,0]
print('Gloss ordering, light angles, floor hooks, foot fade and day restore paths OK')

if '--lighting-only' in sys.argv:
    print('Lighting only. Current external manifest checks are in validation/house/gearlab/check.py.')
    sys.exit(0)

for source in ('hypnoworker','roxanne','love-room','lovehotel','ntr-master'):
    names = ['manifest.csv','cast-manifest.csv'] if source=='hypnoworker' else ['manifest.csv']
    for name in names:
        data = (here/'before'/(source+'-'+name)).read_bytes()
        for path in [lab,actor,wardrobe]:
            digest = lambda f: hashlib.sha256(f.read_bytes()).hexdigest().encode()
            key = path.name.encode()+b','
            backup = here/('contour/before' if path==wardrobe else 'before')/path.name
            data = data.replace(key+digest(backup), key+digest(path))
        assert data==(root.parent/source/'evidence'/name).read_bytes(), (source,name)
print('Six external manifests match backups except for shared code hashes')
