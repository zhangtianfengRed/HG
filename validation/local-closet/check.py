"""Read-only checks for the combined Manaka wardrobe. Run with python -B -X utf8."""
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
import tree_sitter as ts
import tree_sitter_c_sharp as cs

root=Path(__file__).resolve().parents[2]
assets=root/'recreation/Recovered/Assets'
code=assets/'Restored'
def read(path):
    return path.read_text(encoding='utf-8-sig')

parser=ts.Parser(ts.Language(cs.language()))
for path in [code/'GearLab.cs',*code.glob('SourceWardrobe*.cs')]:
    assert not parser.parse(path.read_bytes()).root_node.has_error,path.name
    assert path.with_suffix('.cs.meta').is_file()
    review=root/'validation/wardrobe-fit/review'/path.name
    if review.exists():
        assert path.read_bytes()==review.read_bytes(),path
print('C# syntax, metadata and review copies OK')
gear=read(code/'GearLab.cs')
base=read(code/'SourceWardrobe.cs')
local=read(code/'SourceWardrobeLocal.cs')
assert 'adaptedSource' not in gear and 'SourceWardrobe.LocalWardrobe()' in gear
assert 'SelectPage(' not in local and 'OpenActor();' in local
assert 'local.Replace(this,item)' in base and 'local?.StopOthers(this)' in base
assert 'if(a==b && a.SamePiece(next,old))' in local
assert 'node.Value.forceRenderingOff=replaced || obj.omitted.Contains(node.Key)' in local
assert 'if(local==null)OpenActor();' in base and 'owner.pieces.Clear();' in local
sources=re.findall(r'new SourceWardrobe\("(\w+)",true\)',local)
assert len(sources)==6 and set(sources)=={'HypnoWorker','LoveHotel','LoveRoom','Roxanne','NTRMaster','Atelier'}
def labels(src,key):
    return set(re.findall('"(.+?)"',re.search(key+r'=\{(.*?)\};',src)[1]))
clothes=labels(local,'clothes')
tools=labels(local,'tools')
prop_groups=labels(base,'propGroups')
slots=dict(re.findall('case "(\\w+)":return "(\\w+)";',local.split('static string Category')[1]))
overrides={}
for cases,slot in re.findall(r'((?:case "\d+":\s*)+)return "(\w+)";',local):
    for part in re.findall(r'"(\d+)"',cases):
        assert part not in overrides
        overrides[part]=slot
categories=Counter()
counts=Counter()
expressions=Counter()
motion_count=0
face_keys=set(re.findall(r'    - name: (.*)',read(assets/'zzz-externalencryptasset/trial/selestia/Body.001.asset')))
assert '动作","表情","已穿' in local
assert 'page=facial?Expressions:Motion' in local and 'Where(x=>x.page==Motion)' in local
assert 'row.page!=Expressions' in local and 'row.owner!=faceSources[faceSourceIndex-1]' in local
assert 'active.Run(active.Stop,' in local and 'owner.Play(clip)' in local
face_ids=set()
bones=None
for name in sources:
    folder=assets/'StreamingAssets'/name
    data=json.loads(read(folder/'catalog.json'))
    if bones is None:
        bones=data['bones']
    assert data['bones']==bones
    if name=='HypnoWorker':
        shop=json.loads(read(folder/'Shop/catalog.json'))
        assert shop['bones']==bones
        for key in ['items','meshes','materials','textures']:
            data[key]+=shop[key]
        data['roles']=shop['roles']
    items={i['key']:i for i in data['items']}
    meshes={m['id'] for m in data['meshes']}
    clips={c['id'] for c in data['animations']+data.get('local',[])}
    for clip in data['animations']+data.get('local',[]):
        if clip.get('hidden'):continue
        if clip.get('part') or not (clip.get('faceOnly') or clip.get('face')):
            motion_count+=1
            continue
        ident=(name,clip['id'])
        assert ident not in face_ids
        face_ids.add(ident)
        assert not clip.get('tracks')
        if clip.get('face'):
            assert clip['face'] in face_keys and clip['samples'],ident
        curves=clip.get('facial') or []
        if clip.get('facePath'):
            curves=json.loads(read(folder/clip['facePath']))['facial']
            assert any(len(c['values'])>1 for c in curves),ident
        assert all(c['name'] in face_keys and c['values'] for c in curves),ident
        assert clip.get('face') or curves or ident==('LoveRoom','preset-0')
        dynamic=len(clip.get('samples') or [])>1 or any(len(c['values'])>1 for c in curves)
        expressions[name,'dynamic' if dynamic else 'static']+=1
    assert len(items)==len(data['items'])
    assert all(set(role['keys'])<=items.keys() for role in data.get('roles',[]))
    if name=='LoveRoom':
        assert overrides.keys()<=meshes
    if name=='Roxanne':
        assert set(json.loads(read(folder/'Native/rig.json'))['starter'])<=items.keys()
    members=set()
    kits=[]
    for i in items.values():
        assert i['parts'] and set(i['parts'])<=meshes,(name,i['key'])
        assert set(i.get('actions') or [])<=clips,(name,i['key'])
        if i.get('other'):
            assert i['other'] in items
        g,s=i['group'],i['slot']
        if name=='LoveRoom':
            if g in ('套装','状态套装'):
                s='Set'
            elif i['key']=='glasses':
                s='Glasses'
            elif s=='Accessory' and len(i['parts'])==1:
                s=overrides.get(i['parts'][0].removesuffix('_alt'),s)
        if s=='Set':
            kits.append(i)
        else:
            members.update(i['parts'])
        if g in prop_groups:
            label='装备道具' if g=='道具' else g
            assert label in tools
            counts['tools']+=1
        else:
            label=slots.get(s,'颈饰' if g=='项链颈饰' else '配饰')
            assert label in clothes
            counts['clothes']+=1
        categories[label]+=1
    for kit in kits:
        assert set(kit['parts'])<=members,(name,kit['key'])
        counts['kit nodes']+=len(kit['parts'])
    counts['sets']+=len(kits)
    print(name,len(items),'entries,',len(kits),'component sets')
extras=re.findall(r'HairSource\("([^"]+)","(\w+)"\)',local)
assert [key for _,key in extras]==['Manaka','Missions','HypnoCast']
for label,key in extras:
    folder=assets/'Resources/GearStyles'/key
    items=json.loads(read(folder/'catalog.json'))['items']
    assert len(items)==len({it['key'] for it in items})
    for it in items:
        assert it['slot']=='Hair' and it['group']=='发型'
        assert it['parts']==json.loads(read(folder/(it['key']+'.gearstyle')))['parts']
        categories['发型']+=1
        counts['clothes']+=1
    print(label,len(items),'local hair entries')
assert categories['发型']==83
assert set(categories)==(tools|clothes)-{'全部'}
assert expressions=={('Roxanne','dynamic'):2,('LoveHotel','static'):8,('LoveHotel','dynamic'):7,
                     ('NTRMaster','static'):1,('NTRMaster','dynamic'):11,('LoveRoom','static'):43,('LoveRoom','dynamic'):69},expressions
assert motion_count==1613,motion_count
print('Standalone expressions:',len(face_ids),dict(expressions),'remaining motions:',motion_count)
assert counts=={'clothes':1422+78+55+3+29,'tools':212,'sets':130+14+10+1,'kit nodes':1053+95+52+3},counts
assert 'if(kit && (!legwear || LegwearSet(other,obj.item)))' in local
assert 'if(obj==kit)continue;' in local and 'LegwearSet(other,obj.item) && obj.item.parts.Any' in local
looks=json.loads(read(assets/'StreamingAssets/Atelier/looks.json'))['looks']
assert [look['key'] for look in looks if all(part['slot'] in ('Stockings','Shoes') for part in look['pieces'])]==['atelier-new17']
print(dict(counts))
print(dict(categories))
with (root/'validation/mission-probe/protected-before.csv').open(encoding='utf-8-sig') as f:
    protected=list(csv.DictReader(f))
for row in protected:
    path=Path(row['Path'])
    assert hashlib.sha256(path.read_bytes()).hexdigest()==row['Hash'].lower(),path
print('Shared bind palette:',len(bones),'entries. Unchanged:',[Path(x['Path']).name for x in protected])
print('Static catalog checks OK. No Unity execution or visual checks.')
