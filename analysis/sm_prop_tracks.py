from sm_inspect import *
from pathlib import Path
import json,struct,numpy as np
out=Path('validation/BindProbe/Assets/Resources/MissionsPlus')
target=Path('recreation/Recovered/Assets/zzz-externalencryptasset/trial/selestia/Body.001.asset')
def curves(a):
    m=a.m_MuscleClip.m_Clip.data
    d=m.m_DenseClip
    stream=m.m_StreamedClip
    data=np.array(stream.data,dtype='<u4').tobytes()
    cur=0
    tracks=[[] for _ in range(stream.curveCount)]
    while cur<len(data):
        t,n=struct.unpack_from('<fi',data,cur);cur+=8
        for _ in range(n):
            i,x,y,z,v=struct.unpack_from('<iffff',data,cur);cur+=20
            if -1e-4<=t<1e5:tracks[i].append([t,x,y,z,v])
    for i in range(d.m_CurveCount):
        tracks.append([[d.m_BeginTime+j/d.m_SampleRate,0,0,0,v] for j,v in enumerate(d.m_SampleArray[i::d.m_CurveCount])])
    for v in m.m_ConstantClip.data:tracks.append([[0,0,0,0,v]])
    return tracks
import zlib
hand=next(x for x in load('模型与挂点') if x['节点ID']=='level2:3196')['节点路径'].partition('/')[2]
crc=zlib.crc32(hand.encode())
data=json.loads((out/'Clips.json').read_text(encoding='utf-8-sig'))
rows={r['id']:r for r in data['clips']}
count=0
for x in clips:
    if x['资源ID'] not in rows:continue
    row=rows[x['资源ID']]
    a=objects[x['资源ID']].read()
    bs=a.m_ClipBindingConstant.genericBindings
    if a.m_Name=='Vibrator':
        assert bs[0].typeID==4 and bs[0].attribute==1 and bs[0].path==3550333036
        tr=curves(a)
        assert all(all(not k[-1] for k in line) for line in tr[:2]) and len(tr[2])==2
        row['zCurve']=tr[2][0][1:]
        row['unmappedPath']=bs[0].path
    for i,b in enumerate(bs):
        if b.typeID!=1 or b.path!=crc:continue
        assert all(q.typeID in (95,137,1) for q in bs[:i])
        tr=curves(a)[i]
        assert set(t[-1] for t in tr)=={0,1}
        row['handKeys']=[dict(time=k[0],active=bool(k[-1])) for k in tr]
        count+=1
assert count==5
(out/'Clips.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf8')
inv=json.loads((out/'Wardrobe.json').read_text(encoding='utf8'))
paths={x['节点ID']:x['节点路径'] for x in load('模型与挂点')}
for p in inv['parts']:
    if p['group']!='发型发饰':continue
    folder=paths[p['source']].split('/')[-2]
    if folder in ('Apple Hair','Bob Hair'):
        p['code']=folder
        p['label']={'Apple Hair':'苹果发型 · 5 件','Bob Hair':'短发 · 2 件'}[folder]
    else:p['label']={'PL808':'默认发型','PL3414':'发底'}[p['name']]
(out/'Wardrobe.json').write_text(json.dumps(inv,ensure_ascii=False,indent=1),encoding='utf8')
print(count,hand,crc)

