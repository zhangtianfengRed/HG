from pathlib import Path
import csv,hashlib,UnityPy,json,collections
folder=Path('validation/mission-probe')
base=Path('../secret-missions/analysis')
out=Path('validation/BindProbe/Assets/Resources/MissionsPlus')
out.mkdir(exist_ok=True)
rows=[r for r in csv.DictReader((base/'动画片段.csv').open(encoding='utf-8-sig')) if 'StarterAssetsThirdPerson' in r['引用方'] and r['分类'] not in ('换装','外套开合','拾取与携带')]
env=UnityPy.load(str(folder/'smextras'))
assert len(rows)==229
chart={}
for o in env.objects:
    if o.type.name!='AnimationClip':
        assert o.type.name=='AssetBundle'
        continue
    slot=o.peek_name()
    r=rows[int(slot[7:])]
    b=(base/r['原始数据']).read_bytes()
    assert hashlib.sha256(b).hexdigest()==r['SHA256']
    o.set_raw_data(b)
    chart[o.path_id]=dict(slot=slot,name=r['片段名'],id=r['资源ID'],category=r['分类'],state=r['状态'],sha=r['SHA256'],src=r['原始数据'])
raw=env.file.save(packer='original')
env=UnityPy.load(raw)
counter=collections.Counter()
for o in env.objects:
    if o.type.name!='AnimationClip':continue
    c=o.read()
    row=chart[o.path_id]
    assert row['name']==c.m_Name
    types=sorted(set(b.typeID for b in c.m_ClipBindingConstant.genericBindings))
    row['bindings']=types
    counter[tuple(types)]+=1
    if 95 not in types:print(c.m_Name,types)
assert len(chart)==229
(out/'ExtraClips.bytes').write_bytes(raw)
(out/'Clips.json').write_text(json.dumps({'clips':sorted(chart.values(),key=lambda x:x['slot'])},ensure_ascii=False,indent=1),encoding='utf-8')
print(counter,len(raw))

