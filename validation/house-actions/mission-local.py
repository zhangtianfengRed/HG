"""Join both action selectors to the serialized player clips without starting Unity."""
from pathlib import Path
from collections import Counter
import csv,json,re
import numpy as np
import UnityPy,yaml

here=Path(__file__).resolve().parent
A=here.parents[1]/'recreation/Recovered/Assets'
R=A/'Resources'
def text(p):return p.read_text(encoding='utf-8-sig')
def read(p):return json.loads(text(p))
def script(name):return text(A/'Restored'/(name+'.cs'))

block=next(b for b in text(R/'GearActionMenu.prefab').split('--- !u!') if '  entries:' in b)
menu=yaml.load(block.split('\n',1)[1],Loader=yaml.CSafeLoader)['MonoBehaviour']['entries']
entries=[e for e in menu if e['group']==4 and e['source']=='Missions' and not e['expression']]
assert len(entries)==len({e['id'] for e in entries})==200
assert sum(e['source']=='Missions' and e['expression'] for e in menu)==42
extra={c['slot']:c for c in read(R/'MissionsPlus/Clips.json')['clips']}
faces={p['id'] for p in read(R/'MissionsPlus/Face.json')['items']}
states=read(A/'StreamingAssets/GearMotion/Missions.json')['states']
extras=set(re.findall('"([^"]+)"',script('MissionsPreview').split('string[] extras={')[1].split('};')[0]))
assert len(extras)==16
assert {e['id'] for e in entries}==extras|{k for k,c in extra.items() if c['id'] not in faces and c['category']!='其他角色动作'}
bundle=UnityPy.load(str(R/'Missions/Motions.bytes'))
base={t['m_Name']:(k,t) for k,v in bundle.container.items() for t in [v.read_typetree()]}
supplement=UnityPy.load(str(R/'MissionsPlus/ExtraClips.bytes'))
rows=[];counts=Counter()
for e in entries:
    key=e['id']
    props=''
    if key in extras:
        path,t=base[key]
        source=key
        linked=[s for s in states if s['clip']==key]
        assert e['key'].startswith('mission-')
    else:
        c=extra[key]
        source=c['id']
        path='assets/probeslots/'+key+'.anim'
        t=supplement.container[path].read_typetree()
        assert t['m_Name']==c['name'] and e['category']==c['category']
        linked=[s for s in states if s['id']==source]
        if c['category']=='手机':props='PL922'
        if c.get('handKeys'):
            props='PL3196'
            keys=c['handKeys']
            assert all(a['time']<=b['time'] for a,b in zip(keys,keys[1:]))
            for fps in (24,60,120):
                times=np.arange(0,t['m_MuscleClip']['m_StopTime'],1/fps)
                cursor=0
                for sec in [*times,*times[::-1],*times]:
                    while cursor>0 and sec<keys[cursor-1]['time']:cursor-=1
                    while cursor<len(keys) and sec>=keys[cursor]['time']:cursor+=1
                    assert cursor==sum(k['time']<=sec for k in keys)
        if c.get('zCurve'):
            props='PL3388'
            assert len(c['zCurve'])==4 and np.isfinite(c['zCurve']).all()
    bindings={x['typeID'] for x in t['m_ClipBindingConstant']['genericBindings']}
    if 95 in bindings:
        assert linked and all(s['clip']==t['m_Name'] for s in linked)
        mode='人形'
    else:
        assert t['m_Name'] in ('Covering Breasts','Vibrator')
        mode='局部位移' if props else '右上臂姿势'
    counts[mode]+=1
    if props:counts[props]+=1
    rows.append([key,e['title'],e['category'],source,path,t['m_Name'],mode,props,len(linked)])
assert counts==Counter({'人形':198,'右上臂姿势':1,'局部位移':1,'PL922':5,'PL3196':5,'PL3388':1})
ids={c['id'] for c in extra.values() if c['slot'] in {e['id'] for e in entries}}
for s in states:
    if s['id'] in ids or s['clip'] in extras:
        for r in s['edges']:
            target=states[r['to']]
            assert target['id'] in ids or target['clip'] in extras
for key,bone in [('PL922',41),('PL3196',41),('PL3388',0)]:
    mesh=R/'MissionsPlus/Meshes'/(key+'.asset')
    prefab=text(R/'MissionsPlus/Items'/(key+'.prefab'))
    assert re.search('guid: (\\w+)',text(Path(str(mesh)+'.meta')))[1] in prefab
    raw=text(mesh)
    n=int(re.search(r'm_VertexCount: (\d+)',raw)[1])
    data=bytes.fromhex(re.search(r'_typelessdata: (.*)',raw)[1])
    # The last vertex stream contains four float weights and four int indices.
    assert len(data)==n*80
    skin=np.frombuffer(data,'<f4')[-8*n:].reshape(n,8)
    assert np.allclose(skin[:,:4].sum(1),1)
    assert set(skin[:,4:].copy().view('<i4')[skin[:,:4]>0].tolist())=={bone}
    print(key,n,'vertices bound to palette',bone)
wardrobe=script('MissionsWardrobe')
assert 'BakeMesh(' not in wardrobe and 'new Mesh(' not in wardrobe
assert 'foreach(var prop in fitted.Values)if(prop)prop.gameObject.SetActive(false)' in wardrobe
assert 'MissionSelection=null;' in wardrobe and 'Model.fireEvents=false' in script('MissionsPreview')
assert 'SelectPage(MissionsTab)' not in script('GearLabActions')
assert 'perform(row.mission)' in script('SourceWardrobeLocal')
with (here/'mission-local.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f)
    w.writerow('动作键 标题 分类 来源ID 包内路径 片段 处理方式 临时道具 状态数'.split())
    w.writerows(rows)
print('184 additional + 16 outfit interactions.',dict(counts))
print('No NPC or dedicated dress/strip routes. Hand-key timing checked at 24/60/120 Hz. Static only.')
