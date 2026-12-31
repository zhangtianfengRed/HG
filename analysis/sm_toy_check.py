from sm_inspect import *
import zlib
for k,o in objects.items():
    if o.type.name!='Transform':continue
    try:
        path=[]
        t=o.read()
        while t:
            path.insert(0,t.m_GameObject.read().m_Name)
            full='/'.join(path)
            if zlib.crc32(full.encode()) in (3550333036,1434118621):print('match',k,full,zlib.crc32(full.encode()))
            if not t.m_Father.path_id:break
            t=t.m_Father.read()
    except:pass
for s in ['Armature/Hips/Vibrator','Vibrator','Armature/Hips','Geometry/EyoDefault/Eyo_body']:
    print(s,zlib.crc32(s.encode()))
for x in clips:
    if x['片段名']=='Vibrator':
        a=objects[x['资源ID']].read()
        print(x['资源ID'],x['状态'],[(b.typeID,b.path,b.attribute) for b in a.m_ClipBindingConstant.genericBindings][:8],a.m_MuscleClip.m_StopTime)
        print('events',str(a.m_Events)[:220])
