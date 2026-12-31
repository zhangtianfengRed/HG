"""Static GearLab clothing audit. Reads the live wardrobe and samples the unposed shirt."""
from pathlib import Path
from collections import Counter
import json, re, struct
import numpy as np

here = Path(__file__).resolve().parent
project = here.parents[3]/'recreation/Recovered'
assets = project/'Assets'
stream = assets/'StreamingAssets'
includes = project/'Packages/jp.lilxyzw.liltoon/Shader/Includes'
read = lambda path: path.read_text(encoding='utf-8-sig')
load = lambda path: json.loads(read(path))
look = read(assets/'ManakaRendering/GearLabLook.cs')
form = read(includes/'GearLabForm.hlsl')
assert 'block.SetVector(FabricId,eye || face || skin || hair ? Vector4.zero' in look
assert 'PropertyToID("_GearLabFabric")' in look and 'float4 _GearLabFabric;' in form
assert 'fabric>0.5 && _GearLabFabric.w>0.0' in form
assert 'ddx(positionWS)' in form and 'ddy(positionWS)' in form
assert 'lerp(0.46,1.36,level)' in form and 'smoothstep(3.0,26.0,-min(kx,ky))' in form
assert '0.05*fold' in form and '1.0-0.22*fold' in form
assert 'GearLabLook.SetSurface(r,r.sharedMaterials' in read(assets/'Restored/GearLab.cs')
assert 'lil_pass_forward.hlsl' in read(assets/'Resources/ManakaToon/Manaka_NTRMaster_FresnelAlpha.shader')
for mode in ('normal','lite','fur'):
    src = read(includes/f'lil_pass_forward_{mode}.hlsl')
    assert '#include "GearLabForm.hlsl"' in src and '_GearLabKey.w > 0.0' in src
    assert src.index('fd.origN =') < src.index('GearLabDiffuse(fd)')
    assert src.count('{') == src.count('}') and len(re.findall(r'^\s*#if',src,re.M)) == src.count('#endif')
    if mode != 'normal':
        old = read(here/'before'/f'lil_pass_forward_{mode}.hlsl')
        assert [line for line in src.splitlines() if 'fd.col.a' in line] == [line for line in old.splitlines() if 'fd.col.a' in line]
print('RGB hooks, slot tagging, shared forward includes and original alpha statements OK')

folders = sorted(j.parents[1] for j in stream.glob('*/Urp/materials.json'))
catalog = {j.name:load(j/'catalog.json') for j in folders}
for j in folders:
    if (j/'Shop/catalog.json').exists():
        shop = load(j/'Shop/catalog.json')
        for field in ('materials','items','meshes'):
            catalog[j.name][field].extend(shop[field])
    if (j/'Native/look.json').exists():
        catalog[j.name]['materials'].extend(load(j/'Native/look.json')['materials'])
profiles = {(j.name,x['id']):x for j in folders for x in load(j/'Urp/materials.json')['profiles']}
names = {(n,x['id']):x['name'].lower() for n,c in catalog.items() for x in c['materials']}
slots = 'Shirt Skirt Coat Outfit Set Gloves Shoes Stockings Bra Underwear Swimsuit'.split()
total = Counter()
responses = Counter()
def classify(profile,name,role):
    numbers={v['key']:v['value'] for v in profile['numbers']}
    maps={v['key'] for v in profile['maps'] if v['id']}
    def has(*keywords):return any(k in name for k in keywords)
    reflection=numbers.get('_UseReflection',0)>.5
    def cap(k):return numbers.get('_Use'+k,0)>.5 and numbers.get('_'+k+'Blend',1)>0
    if has('metal','金属','メタル') or (reflection and numbers.get('_Metallic',0)>.65 and '_MetallicGlossMap' not in maps):
        return 'metal'
    if has('cotton','棉','コットン','knit') or 'Fur' in profile['shader']:return 'matte'
    if has('leather','latex','rubber','皮革','レザー'):return 'polished'
    if role=='Stockings' or has('stocking','pantyhose','tights','丝袜','ストッキング'):return 'stockings'
    if has('silk','satin','丝绸','サテン','シルク'):return 'satin'
    if reflection and numbers.get('_Smoothness',0)>.72:return 'polished'
    if cap('MatCap') or cap('MatCap2nd'):return 'satin'
    return 'matte'
for n,c in catalog.items():
    meshes = {x['id']:x for x in c['meshes']}
    count = Counter()
    for item in c['items']:
        if item['slot'] not in slots:
            continue
        count['items'] += 1
        refs = [(part,mid) for part in item['parts'] for mid in meshes[part]['mats']]
        # Apply only matches changes for meshes present in the selected wear state.
        swaps = [(s['part'],s['mat']) for v in item['variants'] for s in v['changes'] if s['part'] in item['parts']]
        count['base'] += len(refs)
        count['swaps'] += len(swaps)
        for part,mid in refs+swaps:
            key = (meshes[part].get('supplier') or n,mid)
            shader,name = profiles[key]['shader'],names[key]
            assert 'lilToon' in shader or shader=='Manaka/NTRMaster/FresnelAlpha',key
            if 'Gem' in shader or 'FakeShadow' in shader:
                count['gem/shadow'] += 1
            elif 'hair' in name or '髪' in name:
                count['hair'] += 1
            else:
                assert not any(token in name for token in ('face','顔','肌','eyelash'))
                assert not name.startswith(('manuka_eye','selestia_body')) and not name.endswith(('_eye','_body'))
                assert name not in ('body','eye')
                count['cloth'] += 1
                responses[classify(profiles[key],name,item['slot'])]+=1
                if 'Fur' in shader or 'Lite' in shader:
                    count['fur/lite'] += 1
    if count:
        print(n,dict(count))
        total.update(count)
assert total['cloth']+total['hair']+total['gem/shadow']==total['base']+total['swaps']
print('Catalog references, including repeated slots',dict(total))
assert sum(responses.values())==total['cloth'] and len(responses)==5
print('Profile estimates by slot, repeated references included',dict(responses))

# Probe the actual panel at triangle centroids. Orthographic front view in supplier coordinates.
part = next(x for x in catalog['Atelier']['meshes'] if x['id']=='a01-Shirt-0')
profile = profiles[part['supplier'],part['mats'][0]]
assert classify(profile,names[part['supplier'],part['mats'][0]],'Shirt')=='satin'
assert next(v['value'] for v in profile['colors'] if v['key']=='_Color')[:3]==[0,0,0]
numbers = {v['key']:v['value'] for v in profile['numbers']}
assert not numbers['_UseReflection'] and numbers['_UseMatCap']
folder = stream/'Atelier'
panel = next(x for x in load(folder/'Appearance/follow.json')['parts'] if x['id']==part['id'])
with open(folder/'meshes.rxb','rb') as f:
    f.seek(part['offset'])
    integer = lambda: struct.unpack('<i',f.read(4))[0]
    size = integer()
    assert size==panel['n']
    f.seek(size*40,1)
    assert integer()==len(part['mats'])
    tri = np.fromfile(f,'<i4',integer()).reshape(-1,3)
with open(folder/'Appearance/follow.rxb','rb') as f:
    f.seek(panel['offset'])
    x = np.fromfile(f,'<f4',size*3).reshape(-1,3).astype(float)
    f.seek(size*20,1)
    normals = np.fromfile(f,'<i2',size*3).reshape(-1,3)/32767
cx,cy,cz = x[tri].mean(1).T
tri = tri[(abs(cx)<.076)&(cy<-.115)&(abs(cz-.958)<.044)]
unit = lambda v: v/np.linalg.norm(v,axis=-1,keepdims=True)
dot = lambda a,b: (a*b).sum(-1)
def smooth(a,b,v):
    t = np.clip((v-a)/(b-a),0,1)
    return t*t*(3-2*t)
def slopes(data):
    return data[tri[:,1:]]-data[tri[:,:1]]
dp,dn = slopes(x),slopes(normals)
projection = dp[:,:,[0,2]]
valid = abs(np.linalg.det(projection))>1e-9
dx = np.linalg.solve(projection[valid],dp[valid])
ds = np.linalg.solve(projection[valid],dn[valid])
n = unit(normals[tri[valid]].mean(1))
ds -= n[:,None,:]*dot(n[:,None,:],ds)[:,:,None]
bend = (dot(ds,dx)/dot(dx,dx)).min(1)
front = smooth(.18,.98,abs(n[:,1]))
fold = smooth(3,26,-bend)*front
assert len(n)>100 and fold.max()>.5
el,yaw = np.radians([23,34])
key = np.array([-np.sin(yaw)*np.cos(el),-np.cos(yaw)*np.cos(el),np.sin(el)])
halfway = unit([0,-1,0]+.36*key)
styles = [tuple(float(x.strip('f')) for x in v.split(',')) for v in
          re.findall(r'return new Vector4\(([^)]+)\)',look.split('static Vector4 FabricResponse')[1].split('public static void SetSurface')[0])]
assert len(styles)==5
assert 'float4 _GearLabFinish;' in form and 'block.SetVector(FinishId,finish)' in look
assert 'Shader.SetGlobalVector(WindowId,cinema.ClothWindow)' in look
assert 'Shader.SetGlobalVector(WindowId,Vector4.zero)' in look and look.count('ResetViewLights();')==2
assert 'role=="Stockings"' in look and 'smoothstep(_GearLabFabric.x,1.0,1.0-lobe)' in form
assert 'lit*(0.77+0.23*front)' in form and 'lerp(0.073,0.176,level)' in form
assert '0.023*_GearLabWindow.w*wrap' in form and 'spread-2.0*vertical' in form
finishes=[tuple(map(float,t.replace('f','').split(','))) for t in
          re.findall(r'finish=new Vector4\(([^)]+),extra\)',look)]
assert len(finishes)==4
metal,polished,stockings,satin,matte=styles
assert matte[1]<stockings[1]<satin[1]<polished[1]
assert finishes[1][0]>0 and finishes[2][0]<0
assert 'GearLabLimitCloth(gearLabBeforeCap' in read(includes/'lil_pass_forward_lite.hlsl')
forward=read(includes/'lil_pass_forward_normal.hlsl')
assert forward.index('OVERRIDE_MATCAP_2ND')<forward.index('GearLabLimitCloth(gearLabBeforeGloss')<forward.index('BEFORE_RIMLIGHT')
assert 'gearLabMetal *= LIL_SAMPLE_2D_ST(_MetallicGlossMap' in forward
for kind in ('normal','lite'):
    name=f'lil_pass_forward_{kind}.hlsl'
    unchanged=lambda p:[line for line in read(p).splitlines() if 'fd.col.a' in line or 'clip(' in line]
    assert unchanged(includes/name)==unchanged(here/'lighting/before'/name)
for stretch,limit,gain in finishes:
    inc=np.linspace(0,4,1001)
    limited=inc*gain/(1+inc*gain/limit)
    assert np.all(np.diff(limited)>0) and limited.max()<=limit and np.all(limited<=inc)
    for metallic in [0,.25,1]:
        rgb=np.array([[.22,-.07,.11],[0,0,0]])
        scale=gain/(1+np.maximum(0,rgb.max(1,keepdims=True))*gain/limit)
        out=rgb-np.maximum(0,rgb)*(1-scale)*(1-metallic)
        assert np.all(out[rgb<=0]==rgb[rgb<=0])
        if metallic==1:assert np.array_equal(rgb,out)
        else:assert abs(out[0,0]/out[0,2]-2)<1e-6
print('Finish tags, both MatCap paths, alpha, native highlight soft ceiling, tint and metal protection OK')
# Isolate the new response, ignoring patterns, source specular, the rim, AA and post effects.
def sample(level,style,albedo,old=False,source=None,no_gloss=False,legacy=False):
    cutoff,peak,fill_scale,fold_scale = style
    side = n@key
    shape = .68*level
    shift = .31*shape
    feather = .26-.058*shape
    broad = smooth(-.48,.80,side-.54*shift)
    cel = smooth(.15-feather,.15+feather,side-shift)
    lit = broad+(cel-broad)*(.25+.22*shape)
    if old:
        assert albedo==0
        return 255*.087*(.32+.77*broad)
    bounce = smooth(-.82,-.06,side-.5*shift)
    shadow = (.53-.12*shape)*(1-bounce)+(.703-.143*shape)*bounce
    ramp = .915+(.82+.18*shape)*(1-lit)*(shadow-.915)
    curve = 1-.065*shape*(1-lit)*(1-smooth(.12,.84,abs(n[:,1])))
    diffuse = albedo*(.17+.83*ramp*curve)
    sheen = smooth(cutoff,1,n@halfway)
    relief = .46+.9*level
    textile=style!=metal and not legacy
    turn = 1-(.58*front+.42*(lit if textile else sheen))
    crease = fold*fold_scale
    diffuse *= 1-relief*(.14*turn*(1-.55*lit)+.05*crease)
    dark = 1-smooth(.025,.38,albedo)
    fill = .079-.033*level+(.038+.079*level)*lit
    shine=relief*lit
    if textile:
        stretch=next(f[0] for st,f in zip(styles[1:],finishes) if st[:3]==style[:3])
        window=source is not None
        light=source if window else key
        vec=light+[0,-1,0]
        h=vec/max(np.linalg.norm(vec),np.sqrt(1e-5))
        spread=np.maximum(0,1-n@h)
        vertical=np.minimum(spread,.5*(n[:,2]-h[2])**2)
        sheen=smooth(cutoff,1,1-spread-stretch*(spread-2*vertical))
        wrap=smooth(-.16,.86,n@light)
        fill=.074-.030*level+(.073+.103*level)*lit*(.77+.23*front)
        fill+=.023*window*wrap*(1-.55*lit)
        extra=.78*.82 if style[:3]==satin[:3] else 1
        shine=wrap*smooth(.02,.45,vec@vec)*extra*(.38+.62*lit)
    body = dark*fill_scale*fill*(.72+.28*front)
    gloss = 0 if no_gloss else sheen*peak*shine*(.32+.68*dark)
    return 255*(diffuse+(.93*body+.98*gloss)*(1-.22*crease)*(1-albedo))

print(len(n),'front panel triangles. Pre-grade green channel P10/P90, 0-255, levels 60 and 90')
for label,style in zip(('metal','polished','stockings','satin','matte'),styles):
    for value in (0,.12,.5,1):
        series = np.array([sample(v,style,value) for v in (0,.6,.9,1)])
        assert np.isfinite(series).all() and series.min()>=0 and series.max()<=255
        bands = np.percentile(series,[10,90],axis=1).T
        if value==0:
            assert np.all(np.diff(bands[:,1]-bands[:,0])>0)
        if value==0 or label=='satin':
            print(label,value,bands[1:3].round(1).tolist())
previous = np.array([sample(v,satin,0,True) for v in (.6,.9)])
current = np.array([sample(v,satin,0) for v in (.6,.9)])
print('Earlier black ramp',np.percentile(previous,[10,90],axis=1).T.round(1).tolist())
assert np.mean(abs(current[1]-current[0]))>3 and np.ptp(current[0])>np.ptp(previous[0])
# Bound the extra contrast from discontinuous derivatives on this panel.
no_fold = (*satin[:3],0)
for value in (0,1):
    accent = sample(1,no_fold,value)-sample(1,satin,value)
    print('Max fold accent, base',value,round(float(accent.max()),1))
    assert accent.min()>=-1e-6 and 0<accent.max()<18
assert numbers['_UseMatCap2nd'] and numbers['_Metallic']==0
for level in (.6,.9):
    for label,st,legacy in [('before',(.875,.125,1,1),True),('now',satin,False)]:
        full=sample(level,st,0,legacy=legacy)
        body=sample(level,st,0,legacy=legacy,no_gloss=True)
        contrast=lambda a:np.diff(np.percentile(a,[10,90]))[0]
        print(label,level,'P99 added gloss %.2f; P90-P10 excluding gloss %.2f'%(np.percentile(full-body,99),contrast(body)))
        if legacy:oldPeak=np.percentile(full-body,99);oldBody=contrast(body)
        else:
            assert np.percentile(full-body,99)<.4*oldPeak
            assert contrast(body)>1.25*oldBody
    # Stress the half-vector at grazing angles, overhead and exactly opposite view.
    for angle in np.arange(0,360,10):
        for elev in [0,25,90]:
            a,e=np.radians([angle,elev])
            direction=np.array([np.sin(a)*np.cos(e),np.cos(a)*np.cos(e),np.sin(e)])
            for st in styles[1:]:
                rgb=sample(level,st,0,source=direction)
                assert np.isfinite(rgb).all() and 0<=rgb.min()<=rgb.max()<=255
print('Panel and window sweep OK. Static estimates only, no Unity execution.')
