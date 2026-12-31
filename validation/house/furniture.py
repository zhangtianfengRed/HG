from pathlib import Path
import json, csv
from PIL import Image
D=Path(__file__).resolve().parent
import UnityPy,numpy as np
from UnityPy.helpers.MeshHelper import MeshHandler
path=D.parents[2]/'ntr-master'
src=next(Path((path/'input/source.txt').read_text(encoding='utf-8-sig').strip()).glob('*_Data'))
env=UnityPy.Environment();env.path=str(src)
db=env.load_file(str(src/'sharedassets5.assets'))
scene=env.load_file(str(src/'level5'))
filters={};renders={};trans={};gos={}
for i,o in scene.objects.items():
 t=o.type.name
 if t=='MeshFilter':
  m=o.read();filters[m.m_GameObject.path_id]=m.m_Mesh.path_id
 if t=='MeshRenderer':
  m=o.read();renders[m.m_GameObject.path_id]=[s.path_id for s in m.m_Materials]
 if t=='Transform':
  m=o.read();trans[i]=m;gos[m.m_GameObject.path_id]=i
from functools import lru_cache
from trimesh.transformations import quaternion_matrix
def vec(m):return np.array([m.x,m.y,m.z])
@lru_cache(None)
def world(i):
 t=trans[i];r=t.m_LocalRotation;T=quaternion_matrix([r.w,r.x,r.y,r.z]);T[:3,:3]=T[:3,:3]@np.diag(vec(t.m_LocalScale));T[:3,3]=vec(t.m_LocalPosition)
 return world(t.m_Father.path_id)@T if t.m_Father.path_id else T

hw=next(Path((path.parent/'hypnoworker/input/source.txt').read_text(encoding='utf-8-sig').strip()).glob('*_Data'))
second=UnityPy.Environment();second.path=str(hw)
home=second.load_file(str(hw/'sharedassets0.assets'))
bedroom=env.load_file(str(src/'sharedassets6.assets'))
sources={}
atlas=np.zeros((2048,2048,3),'u1')
parts={};log=[]
def get_uv(mat,uv,db):
    s=db.objects[mat].read().m_SavedProperties
    tex=next((v.m_Texture.path_id for k,v in s.m_TexEnvs if k=='_BaseMap' and v.m_Texture.path_id),0)
    key=(db.name,tex or -mat)
    if key not in sources:
        n=len(sources);assert n<25
        sources[key]=x,y=n%5*408,n//5*408
        if tex:
            # Sample the supplied base colour into an atlas island with guard texels.
            image=db.objects[tex].read().image.convert('RGB')
            patch=np.asarray(image.resize((400,400),Image.Resampling.LANCZOS))
            atlas[y:y+408,x:x+408]=np.pad(patch,((4,4),(4,4),(0,0)),mode='edge')
        else:atlas[y:y+408,x:x+408]=[74,110,139]
    x,y=sources[key]
    assert np.min(uv)>-.01 and np.max(uv)<1.011,(mat,uv.min(),uv.max())
    return ((uv*[1,-1]+[0,1])*400+[x+4,y+4])/2048,tex
def put(key,i,pos=(0,0,0),yaw=0,scale=1,go=None,material=None,hw=False,sofa=False):
    source=home if hw else bedroom if i==15 else db
    if not go and not hw:go=next((g for g,val in filters.items() if val==i),0)
    mesh=source.objects[i].read()
    h=MeshHandler(mesh);h.process()
    v=np.array(h.m_Vertices)
    n=np.array(h.m_Normals)[:,:3]
    uv=np.array(h.m_UV0)[:,:2]
    if hw:
        v[:,0]*=-1;n[:,0]*=-1
    elif sofa:
        T=world(gos[go]);v=v@T[:3,:3].T+T[:3,3]
        n=n@np.linalg.inv(T[:3,:3])
        v=(v-[ -2.025,0,7.48])[:,[0,2,1]]*[-1,-1,1];n=n[:,[0,2,1]]*[-1,-1,1]
    else:
        v=v[:,[0,2,1]];n=n[:,[0,2,1]]
    if not sofa:
        v-=np.r_[(v.min(0)[:2]+v.max(0)[:2])*.5,v[:,2].min()]
    a=np.deg2rad(yaw)
    rot=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
    v=(v*scale)@rot.T+pos;n=(n/scale)@rot.T
    n=n/np.maximum(1e-10,np.linalg.norm(n,axis=1,keepdims=True))
    for j,idx in enumerate(h.get_triangles()):
        tri=np.array(idx)[:,[0,2,1]]
        vi,ix=np.unique(tri.ravel(),return_inverse=True)
        mat=material or renders[go][j]
        st,tex=get_uv(mat,uv[vi],home if hw else db)
        parts.setdefault(key,[]).append((v[vi],n[vi],st,ix.reshape(-1,3)))
        log.append([key,'HypnoWorker' if hw else 'NTRMaster',source.name,i,mesh.m_Name,go or '',j,mat,tex,len(idx),str(pos),yaw,str(scale)])
for i in (296,360,377,206,220,368):put('Ground/Sofa',i,(-1.926,1.657,.45),scale=(1,.72,1.066),sofa=True)
put('Ground/CoffeeTable',80,(-2.954,1.94,.468),90,(100,100,97),material=13,hw=True)
put('Ground/Pendant',77,(-2.909,1.87,2.433),0,(83,83,74),material=12,hw=True)
put('Ground/Dining',323,(-2.53,4.56,.45),90,(.85,.929,1.15),material=37)
for x in (-3.01,-2.05):
 for s in (-1,1):
    put('Ground/Dining',275,(x,4.56+s*.683,.45),180 if s==1 else 0)
    put('Ground/Dining',227,(x,4.56+s*.232,1.198))
put('Ground/Kitchen',255,(-3.56,6.81,1.338),180,scale=.83)
put('Ground/Kitchen',256,(-1.16,6.65,.45),180,(.87,1,1))
put('Ground/Kitchen',300,(-2.123,6.68,1.334),180)
put('Ground/Kitchen',279,(-2.132,6.721,2.391),-90)
put('Ground/Laundry',332,(2.763,6.637,.479),90)
for level,z,y in [('Ground',.477,4.127),('Upper',3.377,4.634)]:
 put(level+'/Sanitary',207,(1.66,y,z))
 v=6.29 if level=='Ground' else 4.386
 put(level+'/Sanitary',255,(3.775,v+.389,z+.851),180,scale=.82)
 put(level+'/Sanitary',267,(3.997,v+.353,z+.851),scale=.62)
put('Upper/Laptop',252,(-2.14,6.432,4.1))
for i,x,y in [(213,-2.686,6.506),(309,2.034,-.64)]:put('Upper/Books',i,(x,y,4.10),180 if y>0 else 0)
put('Upper/Books',349,(1.77,3.424,5.222),-8)
for i,x,y in [(205,-3.42,3.04),(326,-2.55,3.04),(373,-3.105,2.845),(243,-2.608,2.858)]:
 put('Upper/BedCushions',i,(x,y,3.856 if y>3 else 3.941),180)
for x,y,w in [(-3.868,1.273,1.824),(-3.999,4.81,1.069),(2.902,1.492,1.119)]:
    put('Upper/Throws',15,(x+w*.5,y+.433,3.646),180,((w+.19)/1.84,.812,.965),go=1056,material=31)
out={}
for key,groups in parts.items():
    offset=np.cumsum([0]+[len(r[0]) for r in groups])
    out[key+'-V']=np.vstack([np.column_stack(row[:3]) for row in groups]).astype('f')
    out[key+'-I']=np.vstack([row[3]+o for o,row in zip(offset,groups)]).astype('i')
np.savez_compressed(D/'furniture.npz',**out)
Image.fromarray(atlas).save(D/'Furniture.png')
with open(D/'reuse.csv','w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f);writer.writerow('group source file id mesh rendererGO submesh material texture triangles xyz yaw scale'.split());writer.writerows(log)
print('groups',len(parts),'parts',len(log),'swatches',len(sources),'triangles',sum(r[9] for r in log))
