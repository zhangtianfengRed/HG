"""Static ray views of the actual house meshes and palette. No Unity camera stack."""
from pathlib import Path
import numpy as np, re, sys, json, yaml
from PIL import Image
from embreex import rtcore_scene as rc
from embreex.mesh_construction import TriangleMesh
here=Path(__file__).resolve().parent
D=here.parents[1];A=D.parents[1]/'recreation/Recovered/Assets'
names=['living','dining','washitsu','hall','bedroom','study','kids','kitchen']
marks=[list(map(float,line.replace('f','').split(','))) for line in re.findall(r'new Room\("[^"]+",([^)]+)\)',(A/'ManakaRendering/GearLabHouse.cs').read_text(encoding='utf8'))]
marks.append([-4.004,.464,4.284,171])
sys.path.insert(0,str(here.parent))
import sliders
doorViews={'fusuma':(-1.70,3.35,3.67,98),'shoji':(1.83,.45,1.38,-76),
           'koshi':(-2.02,.45,4.44,89),'bath':(3.82,.45,7.36,180)}
def sm(x):
    x=np.clip(x,0,1);return x*x*(3-2*x)
def norm(v):return v/np.maximum(1e-9,np.linalg.norm(v,axis=-1,keepdims=True))
paint=np.asarray(Image.open(A/'ManakaRendering/GearLabInteriorPaint.png'))
furn=np.asarray(Image.open(A/'KaedeHouse/Furniture.png'))
def sample(tex,uv):
    p=np.clip(uv*len(tex)-.5,0,len(tex)-1.001)
    x,y=p.astype(int).T
    a,b=(p-p.astype(int)).T[:,:,None]
    return ((tex[y,x]*(1-a)+tex[y,x+1]*a)*(1-b)+(tex[y+1,x]*(1-a)+tex[y+1,x+1]*a)*b)/255
def geometry(opening=0):
    objs={}
    for block in (A/'KaedeHouse/KaedeHouse.prefab').read_text().split('--- !u!')[1:]:
        head,doc=block.split('\n',1)
        objs[int(head.split('&')[1])]=yaml.safe_load(doc)
    tr={t['MeshFilter']['m_Mesh']['guid']:list(objs[i-1]['Transform']['m_LocalPosition'].values()) for i,t in objs.items() if 'MeshFilter' in t}
    T=[];parts=[];decor=[]
    for row in json.loads((D/'manifest.json').read_text())['meshes']:
        k=row['part']
        if k.startswith('Garden/') or k in ['Roof/StandingSeams','Roof/Gables']:continue
        content=(A/'ManakaRendering/InteriorMeshes'/Path(row['asset']).name).read_text()
        def field(name):return content.split(name+': ',1)[1].split('\n',1)[0]
        V=np.frombuffer(bytes.fromhex(field('_typelessdata')),'<f4').reshape(-1,8).copy()
        V[:,:3]+=tr[row['guid']]
        V[:,7]=1-V[:,7]
        I=np.frombuffer(bytes.fromhex(field('m_IndexBuffer')),'<u4' if int(field('m_IndexFormat')) else '<u2').reshape(-1,3)
        T.append(V[I])
        parts.extend([k.split('/')[-1] in ('Sofa','CoffeeTable','Pendant','Dining','Kitchen','Laundry','Sanitary','Laptop','Books','BedCushions','Throws')]*len(I))
        decor.extend([parts[-1] or k.endswith(('Interior','Bedding','Decor'))]*len(I))
    for tri in sliders.parts(opening):
        tri[:,:,7]=1-tri[:,:,7]
        T.append(tri);parts.extend([False]*len(tri));decor.extend([True]*len(tri))
    T=np.concatenate(T)
    scenes=[]
    kind=np.array(parts,int)+np.array(decor,int)
    for g in range(3):
        scene=rc.EmbreeScene()
        idx=np.flatnonzero(kind==g)
        mesh=TriangleMesh(scene,T[idx,:,:3].copy().reshape(-1,3),np.arange(len(idx)*3,dtype='i').reshape(-1,3))
        scenes.append((scene,mesh,idx))
    return scenes,T,np.array(parts)
def render(name,width,output=None):
    showcase=name.split('-')[0] in doorViews
    x,y,z,yaw=doorViews[name.split('-')[0]] if showcase else marks[names.index(name)][:4]
    scenes,T,parts=geometry(.68 if name.endswith('-open') else 0)
    front=np.array([-np.sin(np.radians(yaw)),0,np.cos(np.radians(yaw))])
    pt=np.array([x,y,z]);up=np.array([0,1,0])
    angle=np.deg2rad(12 if name=='kitchen' else 5)
    cam=front*np.cos(angle)+up*np.sin(angle)
    center=pt+up*(1.06 if showcase else .86)
    phi=np.arange(64)*np.pi/32
    disk=center+.115*(np.outer(np.cos(phi),np.cross(front,up))+np.outer(np.sin(phi),up*np.cos(angle)-front*np.sin(angle)))
    points=np.vstack([center,disk]).astype('f')
    arm=min(2.92 if showcase else 3.1,min(min(sc.run(points,np.tile(cam,(len(points),1)).astype('f'),output=1)['tfar']) for sc,_,_ in scenes)-.15)
    eye=center+cam*arm
    tan=min(np.tan(np.deg2rad(34)),np.tan(np.deg2rad(19))*3.1/arm)
    W=width*2; H=2*round(width*.788)
    dst=np.zeros((H,W,3),'u1')
    for j in range(0,H,72):
        v,u=np.mgrid[j:min(j+72,H),0:W].reshape(2,-1)
        sx=(2*u+1-W)/H;sy=(H-2*v-1)/H
        rays=-cam+tan*(np.outer(sx,np.cross(front,up))+np.outer(sy,up*np.cos(angle)-front*np.sin(angle)))
        best=np.full(len(u),100.)
        ids=np.full(len(u),-1);a=np.zeros((len(u),1));b=a.copy()
        for g,(sc,mesh,idx) in enumerate(scenes):
            res=sc.run(np.tile(eye,(len(rays),1)).astype('f'),rays.astype('f'),output=1)
            take=(res['primID']>=0)&(res['tfar']<best)
            best[take]=res['tfar'][take]
            ids[take]=idx[res['primID'][take]]
            a[take,0]=res['u'][take];b[take,0]=res['v'][take]
        V=T[ids,0]*(1-a-b)+T[ids,1]*a+T[ids,2]*b
        p=V[:,:3];n=norm(V[:,3:6]);uv=V[:,6:]
        tex=sample(paint,uv);c=tex[:,:3]
        src=parts[ids];loose=src|((tex[:,3]>.25)&(tex[:,3]<.8))
        lum=~src&(tex[:,3]>.8)
        if src.any():
            rgb=sample(furn,uv[src])[:,:3]
            tile=(uv[src]*2048//408)@[1,5]
            val=rgb@np.array([.25,.63,.12])[:,None]
            f=.84*rgb+.16*val
            oak=tile==0
            f[oak]=[.615,.415,.355]+(val[oak]-.52)*.21
            f[tile==1]=[.225,.34,.48]+(val[tile==1]-.16)*.28
            f[tile==3]=.41*f[tile==3]+np.array([.69,.49,.405])*.59
            f[tile==18]=[.68,.395,.405]+(val[tile==18]-.25)*.26
            cloth=(tile==2)|(tile==17)
            f[cloth]=[.61,.36,.36]+(.82*sm((val[cloth]-.34)/.41)+.18*val[cloth])*[.3,.45,.38]
            fridge=(tile==7)|(tile==10)
            stripe=abs((p[src,0]*.74-p[src,1]*.32)%1-.45)[:,None]
            f[fridge]=([.22,.23,.32]+sm((val-.08)/.31)*[.43,.49,.49]+.08*val+(1-sm((stripe-.12)/.02))*.052)[fridge]
            door=(tile==7)&(p[src,2]<6.41)
            q=p[src,:2]-[-1.36,1.72]
            q+=q[:,::-1]*[.11,-.11]
            post=(1-sm((np.max(abs(q)-[.08,.106],axis=1)+.004)/.008))*door
            rule=(abs(q[:,0])<=.055)&(abs(q[:,1]+.018)<=.052)&((q[:,1]*35)%1<=.2)
            f+=([1,.92,.71]-.27*rule[:,None]-f)*post[:,None]
            f+=([.95,.36,.32]-f)*((1-sm((np.linalg.norm(q-[0,.088],axis=1)-.014)/.008))*door)[:,None]
            f[tile==5]=.42*f[tile==5]+np.array([1,.92,.87])*.58
            c[src]=f
        facing=(n[:,0]*np.sign(p[:,0])*.56+n[:,1]*.69+n[:,2]*np.sign(p[:,2]-3.6)*.46)[:,None]
        key=sm((facing-.05)/.16)
        tint=[.63,.65,.83]+key*[.34,.26,.08]+sm((facing-.56)/.12)*[.105,.085,.055]
        edge=1-np.clip((norm(eye-p)*n).sum(1,keepdims=True),0,1)
        flat=(c*tint+[.028,.023,.044])*(1-.22*sm((edge-.78)/.18))
        flat+=sm((edge-.6)/.16)*key*[.095,.073,.062]
        c[loose]=(flat*(.78+.22*sm((p[:,1:2]-y)/.34)))[loose]
        c[lum]+=c[lum]**2*.26
        air=sm((-(p-pt)@front-.45)/3.75)[:,None]
        c+=([.48,.49,.68]-c)*.15*air
        c=c*[.925,.915,.962]+[.012,.011,.024]
        c[ids<0]=[.16,.23,.29]
        dst[v,u]=(255*np.clip(c,0,1)+.5).astype('u1')
    Image.fromarray(dst).resize((W//2,H//2),Image.Resampling.LANCZOS).save(output or (D.parent/'house-doors' if showcase else here)/(name+'.png'))
    print(name,flush=True)
if __name__=='__main__':
    for name in sys.argv[2:] or names:render(name,int(sys.argv[1]))
