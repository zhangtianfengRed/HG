from sm_inspect import *
from UnityPy.helpers.MeshHelper import MeshHandler
from collections import Counter
from functools import lru_cache
folder=Path('validation/mission-probe')
target=(Path('validation/BindProbe/Assets/SelekaTestRig.prefab')).read_text(encoding='utf-8-sig')
names=set(re.findall(r'^  m_Name: (.+)$',target,re.M))
@lru_cache(None)
def bone(k):
    return objects[k].read().m_GameObject.read().m_Name
rows=[]
for item in clothes:
    key=next(k for k in item['渲染组件'].split(' | ') if objects[k].type.name in ('MeshRenderer','SkinnedMeshRenderer'))
    obj=objects[key]
    r=obj.read()
    m=re.findall(r'\[([^\]]+)\]',item['网格'])[-1]
    mesh=objects[m].read()
    bones=[bone(key.split(':')[0]+':'+str(ptr.path_id)) if ptr.path_id else 'NULL' for ptr in getattr(r,'m_Bones',[])]
    h=MeshHandler(mesh)
    h.process()
    b=set()
    for ids,weights in zip(h.m_BoneIndices or [],h.m_BoneWeights or []):
        b.update(bones[i] for i,w in zip(ids,weights) if w>0.00001)
    if b:
        state='有异名骨骼' if b-names else '权重骨同名'
    elif h.m_BoneIndices and len({tuple(i) for i in h.m_BoneIndices})==1 and len(h.m_BoneIndices[0])==1:
        b={bones[h.m_BoneIndices[0][0]]}
        state='单骨挂点'
    else:
        state='无蒙皮'
    rows.append([item['对应物件'],item['节点名'],key,m,len(mesh.m_BindPose),len(bones),len(b),state,' | '.join(sorted(b-names)),' | '.join(sorted(b&names)),item['主贴图']])
with (folder/'weights.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f)
    w.writerow(['部件','节点','组件','网格','绑定姿势','骨骼','有效骨骼','对照','目标副本未同名','目标副本同名','贴图'])
    w.writerows(rows)
print(Counter(x[7] for x in rows))
player=Path('recreation/Recovered/Assets/zzz-externalencryptasset/Player.prefab').read_text(encoding='utf-8-sig')
allnames=set(re.findall(r'^  m_Name: (.+)$',player,re.M))
print('missing but elsewhere in Player', sorted({n for x in rows for n in x[8].split(' | ') if n and n in allnames}))
for x in rows:
    if x[0] in ('白衬衫','作战靴','长筒袜','眼镜','百褶裙','连帽衫','牛仔长裤','手套'):print(str(x[:9])[:190])






