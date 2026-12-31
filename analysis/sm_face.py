from sm_inspect import *
from pathlib import Path
import json,struct,numpy as np
out=Path('validation/BindProbe/Assets/Resources/MissionsPlus')
target=Path('recreation/Recovered/Assets/zzz-externalencryptasset/trial/selestia/Body.001.asset')
names=set(x.strip("'") for x in re.findall(r'^    - name: (.*)$',target.read_text(),re.M))
shapes={c.nameHash:c.name for c in objects['sharedassets1.assets:322'].read().m_Shapes.channels}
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
def sample(track,t):
    if not track:return 0
    k=max(0,np.searchsorted([p[0] for p in track],t,side='right')-1)
    time,a,b,c,d=track[k]
    if k+1==len(track):return d
    dt=max(0,t-time)
    return ((a*dt+b)*dt+c)*dt+d
rows=[]
for r in clips:
    a=objects[r['资源ID']].read()
    bindings=a.m_ClipBindingConstant.genericBindings
    if not bindings or any(b.typeID!=137 for b in bindings):continue
    tracks=curves(a)
    assert len(bindings)==len(tracks)
    n=1 if all(len(t)<=1 for t in tracks) else 1+int(np.ceil(a.m_MuscleClip.m_StopTime*30))
    changes=[];omit=[]
    for b,tr in zip(bindings,tracks):
        assert b.path==2288965517
        name=shapes.get(b.attribute,'?')
        values=[round(float(sample(tr,min(a.m_MuscleClip.m_StopTime,i/30))),4) for i in range(n)]
        matches=[k for k in names if k.lower()==name.lower()]
        if name not in names and len(matches)==1:name=matches[0]
        if name in names:changes.append(dict(name=name,values=values))
        elif any(values):omit.append(name)
    print(a.m_Name, len(changes),sum(any(c['values']) for c in changes),n,'missing',omit[:6])
    rows.append(dict(id=r['资源ID'],channels=changes,omitted=omit))
(out/'Face.json').write_text(json.dumps({'items':rows},ensure_ascii=False,allow_nan=False),encoding='utf-8')



