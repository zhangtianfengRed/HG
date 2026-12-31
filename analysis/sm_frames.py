from sm_survey import *
from functools import lru_cache
from pathlib import Path
from collections import Counter,defaultdict
import json,shutil,hashlib
def local(t):
    q=t.m_LocalRotation
    x,y,z,w=q.x,q.y,q.z,q.w
    p=t.m_LocalPosition
    s=t.m_LocalScale
    result=np.eye(4)
    result[:3,3]=[p.x,p.y,p.z]
    result[:3,:3]=np.array([[1-2*y*y-2*z*z,2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*x*x-2*z*z,2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*x*x-2*y*y]])@np.diag([s.x,s.y,s.z])
    return result
@lru_cache(None)
def world(k):
    t=objects[k].read()
    if not t.m_Father.path_id:return local(t)
    return world(k.split(':')[0]+':'+str(t.m_Father.path_id))@local(t)
def frame(key):
    return world(key.split(':')[0]+':'+str(objects[key].read().m_Component[0].component.path_id))
def trans(m,v):return v@m[:3,:3].T+m[:3,3]
ref=np.linalg.inv(frame('level2:777'))
entries=load('模型与挂点')
if __name__=='__main__':
    for x in entries:
        if x['分类'] not in ('穿戴','兔装附加节点','泳装附加节点','特殊道具','手机','头发与发饰') or not x['模型文件']:continue
        go,t,m,h=row_data(x)
        k=x['节点ID']
        v=trans(ref@frame(k),np.array(h.m_Vertices))*100
        print(x['对应物件'],k,x['角色标识'],np.round(v.min(0),3),np.round(v.max(0),3),len(h.get_triangles()),x['材质'][:40])

