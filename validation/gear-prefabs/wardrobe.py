"""Index donor records offline. Unity imports the four dependency levels, never the player."""
from assets import *
from collections import Counter, defaultdict
from functools import lru_cache
import sys
import csv
S=A/'StreamingAssets'
B=A/'GearBake'
sources='HypnoWorker Roxanne LoveHotel NTRMaster LoveRoom Atelier HypnoCast'.split()
types={'geartex':'GearTextureImporter','gearlook':'GearMaterialImporter','gearpart':'GearMeshImporter','gearwear':'GearOutfitImporter'}
def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig')) if p.exists() else {}
def index(rows):
    return {x['id']:x for x in rows}
def safe(key):
    assert not re.search(r'[\\/*?"|~<>@#]',key),key
    return key.replace(':','@').replace('.','~')
def path(p):
    return p.relative_to(A.parent).as_posix()
catalogs={}
images={}
looks={}
surfaces={}
styles={}
bases={}
panels={}
states={}
mesh={}
tails={}
clips={}
recipes={}
def emit(p,record):
    name=path(p)
    if name in recipes:assert recipes[name]==record,name
    recipes[name]=record
    return name
def source(s):
    root=S/s
    c=read(root/'catalog.json')
    catalogs[s]=c
    shop=read(root/'Shop/catalog.json')
    native=read(root/'Native/look.json')
    urp=read(root/'Urp/materials.json')
    style=read(root/'Appearance/profiles.json')
    bases[s]=index(read(root/'Appearance/geometry.json')['parts'])
    panels[s]=index(read(root/'Appearance/follow.json').get('parts',[]))
    states[s]=read(root/'Appearance/states.json')
    mesh[s]=index(c['meshes']+shop.get('meshes',[]))
    clips[s]=c['animations']+c.get('local',[])
    looks[s]=index(urp['profiles'])
    surfaces[s]=index(native.get('materials',[])+c['materials']+shop.get('materials',[]))
    styles[s]=index(style['profiles'])
    images[s]={}
    for obj,file in [(c,'textures.rxb'),(shop,'Shop/textures.rxb'),(style,'Appearance/detail.rxb'),(urp,'Urp/extra.rxb'),(native,'Native/textures.rxb')]:
        for t in obj.get('textures',[]):
            p=S/'HypnoWorker'/t['shared'] if t.get('shared') else root/file
            images[s].setdefault(t['id'],(p,t))
    tails[s]=index(read(S/'ManakaMips'/(s+'.json')).get('textures',[]))
    c['localItems']=c['items']+shop.get('items',[])
    assert c['bones']==catalogs['HypnoWorker']['bones']
def block(p,t):
    assert 0<=t['offset']<t['offset']+t['length']<=p.stat().st_size,(p,t)
    return path(p)
@lru_cache(None)
def texture(s,k):
    p,t=images[s][k]
    r=dict(info=t,file=block(p,t))
    tail=tails[s].get(k)
    if tail and t['mips']==1 and not t.get('cube') and all(t[a]==tail[a] for a in ('width','height','format')):
        r.update(tail=tail,mipFile=block(S/'ManakaMips'/(s+'.rxb'),tail))
    return emit(B/'Images'/s/(safe(k)+'.geartex'),r)
@lru_cache(None)
def material(s,k):
    surf=surfaces[s][k]
    profile=looks[s].get(k)
    if profile:
        shader=profile['shader']
        refs={t['id'] for t in profile['maps'] if t.get('id')}
    else:
        blend=surf.get('transparent') or (surf['queue']>=3000 and surf['color'][3]<.997)
        shader='Hidden/lilToonTransparent' if blend else 'Hidden/lilToonCutout' if 2450<=surf['queue']<2500 else 'lilToon'
        refs={surf[b] for b in ('baseTex','bump','alpha','metal','emit') if surf.get(b)}
    template=R/'ManakaToon'/(shader.replace('/','_').replace(' ','_')+'.mat')
    assert template.exists(),template
    r=dict(surface=surf,template=path(template),bindings=[dict(id=x,file=texture(s,x)) for x in sorted(refs)],
           cloth=styles[s].get(k,{}).get('cloth',k.startswith('hw:') or not profile))
    if profile:r['profile']=profile
    return emit(R/'GearLooks'/s/(safe(k)+'.gearlook'),r)
def part(s,mode,k,floor,rig,rigpath,actor):
    local=mode=='Local'
    native=mode=='Native' and not floor
    original=mesh[s][k]
    src=original['supplier'] if original.get('original') else s
    key=original.get('original') or k
    t=mesh[src][key]
    spec=rig[key] if native else t
    root=S/src
    files=[root/('Native/meshes.rxb' if native else 'Shop/meshes.rxb' if key.startswith('hw:') else 'meshes.rxb')]
    block(files[0],spec)
    rec=dict(source=src,part=t,local=local,floor=floor)
    if t.get('extraUV'):files.append(root/(key+'.uv.bytes'))
    if not floor:
        if native:
            rec['rigFile']=path(rigpath)
            files.append(rigpath)
            if spec.get('shapes'):files.append(root/'Native/shapes.rxb')
        if not key.startswith('hw:'):
            rec['basis']=bases[src][key]
            panel=panels[src].get(key) if local else None
            if panel:rec.update(panel=panel,follow=True)
            files.append(root/'Appearance'/('follow.rxb' if panel else 'surface.rxb'))
        tracks=[]
        for clip in clips[s]:
            a={f:clip[f] for f in ('part','id','manual','sync','offset','length','frames') if f in clip}
            a['tracks']=[dict(part=key,axis=x['axis'],weights=x['weights']) for x in clip.get('tracks',[]) if x['part']==k]
            if clip.get('part')==k:
                a['part']=key
                files.append(root/'local.rxb')
            elif not a['tracks']:continue
            else:a.pop('part',None)
            tracks.append(a)
        rec['tracks']=tracks
        controls=[{f:x[f] for f in ('part','label','offset','weights','n')} for x in states[s].get('controls',[]) if x['part']==k] if local else []
        if controls:
            rec['controls']=controls
            files.append(root/'Appearance/states.rxb')
        assert s==src or not (tracks or controls)
    assert all(f.exists() for f in files),files
    rec['files']=sorted(set(map(path,files)))
    target=B/'Meshes'/src/(actor or mode)/(safe(key)+('.floor' if floor else '')+'.gearpart')
    # Some borrowed panels use the supplier mesh but deliberately omit its own animation tracks.
    if s!=src and path(target) in recipes and recipes[path(target)]!=rec:
        target=target.with_name(s+'-'+target.name)
    return emit(target,rec)
def outfits(s,mode,actor=''):
    local=mode=='Local'
    c=catalogs[s]
    items={it['key']:it for it in c['localItems' if local else 'items']}
    rigpath=S/s/'Native'/((actor or 'rig')+'.json')
    rig={}
    if mode=='Native':
        rig=index(read(rigpath)['parts'])
        ids=list(rig) if actor else ['skin','face']
        for k in ids:
            if k not in mesh[s]:mesh[s][k]=dict(id=k,mats=rig[k]['mats'])
        items[actor or 'base']=dict(name=actor or 'base',parts=ids)
    pairs={x['key']:x for x in states[s].get('pairs',[])} if local else {}
    for key,it in items.items():
        ids=it['parts']
        if key in pairs and it['name'] in ('Towel_Open','Jacket_Open'):ids=items[pairs[key]['regular']]['parts']
        floor=bool(it.get('floor'))
        nodes=[]
        for k in ids:
            p=mesh[s][k]
            supply=p.get('supplier') or s
            mats=[material(supply,m) for m in p['mats']]
            nodes.append(dict(id=k,mesh=part(s,mode,k,floor,rig,rigpath,actor),mats=mats))
        for var in it.get('variants',[]):
            for change in var['changes']:
                if change['part'] in ids:material(mesh[s][change['part']].get('supplier') or s,change['mat'])
        emit(R/'GearWear'/s/mode/(safe(key)+'.gearwear'),dict(name=it['name'],floor=floor,parts=nodes))
def collect():
    for s in sources:source(s)
    for s in sources[:-1]:
        outfits(s,'Local')
        if s in ('Roxanne','HypnoWorker'):
            outfits(s,'Preview')
            outfits(s,'Native')
    for actor in read(S/'HypnoCast/cast.json')['actors']:outfits('HypnoCast','Native',actor['id'])
    # The cast has a single combined outfit per actor. Use the reviewed source
    # renderer IDs to separate hair from clothing, hairpins, glasses and faces.
    cast_hair=defaultdict(set)
    with (work.parent/'hair-switch/cast.csv').open(encoding='utf-8-sig') as f:
        for row in csv.DictReader(f):cast_hair[row['actor']].add(row['renderer'])
    for actor,ids in cast_hair.items():
        outfit=recipes[path(R/'GearWear/HypnoCast/Native'/(actor+'.gearwear'))]
        assert ids<={node['id'] for node in outfit['parts']}
        for node in outfit['parts']:
            if node['id'] in ids:recipes[node['mesh']]['hair']=True
    # Qualify shared panels once by their individual equipment slot, never a kit's label.
    roomSlots={}
    mapping=(A/'Restored/SourceWardrobeLocal.cs').read_text(encoding='utf8').split('switch(item.parts')[1].split('default:')[0]
    for segment,slot in re.findall(r'((?:\s*case "[^"]+":)+)return "([^"]+)";',mapping):
        for key in re.findall(r'case "([^"]+)"',segment):roomSlots[key]=slot
    for s in sources[:-1]:
        for item in catalogs[s]['localItems']:
            if item.get('floor') or item['slot']=='Set' or item['name'] in ('Towel_Open','Jacket_Open'):continue
            for k in item['parts']:
                role=roomSlots.get(k.removesuffix('_alt'),item['slot']) if s=='LoveRoom' else item['slot']
                if role not in ('Shirt','Skirt','Coat','Outfit','Hair'):continue
                for mode in ('Local','Preview','Native'):
                    wear=recipes.get(path(R/'GearWear'/s/mode/(safe(item['key'])+'.gearwear')))
                    if not wear:continue
                    for node in wear['parts']:
                        if node['id']!=k:continue
                        partRecord=recipes[node['mesh']]
                        if role=='Hair':
                            partRecord['hair']=True
                        elif not partRecord.get('controls') and not partRecord.get('tracks'):
                            partRecord['fabric']=role
    for rec in recipes.values():
        if not rec.get('hair'):continue
        if 'rigFile' in rec:
            joints=read(A.parent/rec['rigFile'])['joints']
            rec['headIndex']=next(i for i,j in enumerate(joints) if j.get('drive')=='Head')
        else:rec['headIndex']=catalogs[rec['source']]['bones'].index('Head')
    assert len(set(k.lower() for k in recipes))==len(recipes)
    print(Counter(k.split('.')[-1] for k in recipes))
    print('Parts in prefabs',sum(len(v['parts']) for k,v in recipes.items() if k.endswith('.gearwear')))
def dump(v):
    return json.dumps(v,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n'
def generate():
    for name,rec in recipes.items():
        p=A.parent/name
        folder(p.parent)
        write(p,dump(rec))
        script=A/'Editor'/(types[p.suffix[1:]]+'.cs')
        write(Path(str(p)+'.meta'),f"""fileFormatVersion: 2
guid: {uid(p)}
ScriptedImporter:
  internalIDToNameTable: []
  externalObjects: {{}}
  serializedVersion: 2
  userData:
  assetBundleName:
  assetBundleVariant:
  script: {{fileID: 11500000, guid: {uid(script)}, type: 3}}
""")
if __name__=='__main__':
    collect()
    if '--write' in sys.argv:generate()
