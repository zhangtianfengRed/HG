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
for x in clips:
    a=objects[x['资源ID']].read()
    bb=a.m_ClipBindingConstant.genericBindings
    if a.m_Name=='Vibrator' or any(b.path==1304357220 for b in bb):
        tracks=curves(a)
        print(x['资源ID'],a.m_Name,len(tracks),len(bb),a.m_MuscleClip.m_StopTime)
        for i,b in enumerate(bb):
            if b.typeID!=95:print(i,b.typeID,b.path,[(round(t[0],4),round(t[-1],6)) for t in tracks[i][:4]])
        print('bool tracks',[(i,[(round(k[0],5),k[-1]) for k in tr[:4]]) for i,tr in enumerate(tracks) if len(set(k[-1] for k in tr))==2 and all(k[-1] in (0,1)for k in tr)][:3])

    if a.m_Name=='Vibrator':
        print('raw',str(tracks)[:650])
        t=objects['level2:3388'].read().m_Component[0].component.read()
        while t:
            print(t.m_GameObject.read().m_Name,t.m_LocalPosition,t.m_LocalScale)
            if not t.m_Father.path_id:break
            t=t.m_Father.read()
