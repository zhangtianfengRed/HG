"""Stage only meshes, textures and clip data for the isolated fitting project."""
from sm_proportions import *
from UnityPy.helpers.MeshHelper import MeshHandler
import shutil, json,hashlib
types={'运动鞋':('Shoes',5),'长筒袜':('Socks',3),'白衬衫':('Shirt',1),
       '百褶裙':('Skirt',2),'复古夹克':('Jacket',1),'胸衣':('Bra',8),'内裤':('Panty',8)}
out=dst/'Resources/Missions'
(out/'Textures').mkdir(parents=True,exist_ok=True)
rows=[]
# A smooth, regularized displacement field driven only by corresponding rest joints.
match=['Hips','Spine','Chest','Neck','Head']
match += [b+'_'+side for b in ('UpperLeg','LowerLeg','Foot','Toe','UpperArm','LowerArm','Hand','Breast') for side in ('L','R')]
src=np.array([source[k] for k in match])*100
dest=np.array([target[k] for k in match])
def kernel(v):return np.linalg.norm(v[:,None,:]-src[None,:,:],axis=-1)
aff=np.c_[np.ones(len(src)),src]
mat=np.block([[kernel(src)-np.eye(len(src))*.004,aff],[aff.T,np.zeros((4,4))]])
solution=np.linalg.solve(mat,np.vstack((dest-src,np.zeros((4,3)))))
def warp(p):
    return p+np.c_[kernel(p),np.ones(len(p)),p]@solution
assert np.max(np.linalg.norm(warp(src)-dest,axis=1))<.002
for x in clothes:
    if x['对应物件'] not in types:continue
    name,slot=types[x['对应物件']]
    r=objects[x['渲染组件']].read()
    m=r.m_Mesh.read()
    assert len(m.m_BindPose)==197 and len(r.m_Bones)==197
    rig=[p.read().m_GameObject.read().m_Name for p in r.m_Bones]
    bm=np.array([[getattr(b,f'e{i}{j}') for i in range(4) for j in range(4)] for b in m.m_BindPose],dtype=float).reshape(-1,4,4)
    for key in match:
        assert np.linalg.norm(np.linalg.inv(bm[rig.index(key)])[:3,3]-source[key])<.00001
    h=MeshHandler(m);h.process()
    v=warp(np.array(h.m_Vertices)*100)
    uv=np.array(h.m_UV0)[:,:2]
    tri=np.array(h.get_triangles()[0],dtype=np.int32).reshape(-1,3)
    assert len(v)==len(uv) and len(h.get_triangles())==1 and tri.max()<len(v)
    tex=base/'analysis'/x['主贴图']
    shutil.copyfile(tex,out/'Textures'/tex.name)
    rows.append(dict(name=name,slot=slot,label=x['对应物件'],mesh=x['网格'],renderer=x['渲染组件'],
                    material=x['材质'],texture=x['主贴图'],tex=tex.name,
                    sha256=hashlib.sha256(tex.read_bytes()).hexdigest()))
    data={'p':v.flatten().tolist(),'uv':uv.flatten().tolist(),'tri':tri.flatten().tolist()}
    (dst.parent/(name+'.json')).write_text(json.dumps(data,allow_nan=False))
    print(name,len(v),np.round(v.min(0),3),np.round(v.max(0),3))
assert len(rows)==7
source_clips=[r for r in clips if r['分类'] in ('换装','外套开合','拾取与携带')]
assert len(source_clips)==30
(dst.parent/'missions.json').write_text(json.dumps(dict(items=rows,clips=[{'name':x['片段名'],'id':x['资源ID'],'group':x['分类'],'sha256':x['SHA256']} for x in source_clips]),ensure_ascii=False,indent=2),encoding='utf8')
shutil.copyfile('validation/mission-probe/probe.bundle',out/'Motions.bytes')

