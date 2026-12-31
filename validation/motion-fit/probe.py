"""Static bind-space probes for GearLab. Distances are in meters."""
from pathlib import Path
import sys, os, json, re, csv
import numpy as np
D=Path(__file__).resolve().parent
P=D.parents[1]
A=P/'recreation/Recovered/Assets'
S=A/'StreamingAssets'
sys.path[:0]=[str(D.parent/'house/deps'),str(D.parent/'wardrobe-fit')]
from embreex import rtcore_scene as rc
from embreex.mesh_construction import TriangleMesh
cwd=Path.cwd()
os.chdir(D.parent/'wardrobe-fit')
import body
v,n,w,ids,t,m,bp=body.parse('Selestia_body')
v=body.current(v,m)
os.chdir(cwd)
centers=np.linalg.inv(bp)[:,:3,3]
def read(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def load(r):
    src=S/r['source']
    part=r['part']
    with open(src/('Shop' if part['id'].startswith('hw:') else '')/'meshes.rxb','rb') as f:
        f.seek(part['offset'])
        x,uv,i,b,tri=body.readmesh(f.read(part['length']),dict(part,offset=0))
    panel=r.get('panel')
    if panel or r.get('basis',{}).get('fit',-1)>=0:
        q=panel or r['basis'];count=q['n']
        with open(src/'Appearance'/('follow.rxb' if panel else 'surface.rxb'),'rb') as f:
            f.seek(q['offset'] if panel else q['fit'])
            x=np.fromfile(f,'<f4',3*count).reshape(-1,3).astype(float)
            i=np.fromfile(f,'u1',4*count).reshape(-1,4)
            b=np.fromfile(f,'<f4',4*count).reshape(-1,4)
    return x,i,b,tri
def rise(x,l,h):
    a=np.clip((x-l)/(h-l),0,1)
    return a*a*(3-2*a)
def figure(p):
    x,y,z=p.T;u=abs(x)
    def zone(a,b,c,d):return rise(z,a,b)*rise(z,d,c)
    f=np.zeros((len(x),8,3))
    core=rise(u,.167,.107)
    chest=zone(.865,.932,1.004,1.081)*rise(y,-.029,-.096)*rise(u,.134,.085)
    f[:,0,:]=np.stack([.069*x,np.full_like(x,-.017),.17*(z-.966)],1)*chest[:,None]
    thigh=zone(.33,.47,.593,.711)*rise(u,.204,.14)
    f[:,2,0]=.11*(x-np.sign(x)*.069)*thigh*rise(u,.002,.026)
    f[:,2,1]=.1*(y+.009)*thigh
    f[:,3,1]=.014*zone(.56,.665,.739,.833)*rise(y,-.012,.055)*core
    f[:,4,0]=.092*x*zone(.535,.676,.759,.865)*rise(u,.20,.146)
    waist=zone(.722,.81,.865,.94)*core
    f[:,5,0]=.098*x*waist;f[:,5,1]=.103*(y+.035)*waist
    f[:,6,1]=-.011*zone(.714,.776,.84,.918)*rise(y,-.025,-.081)*core
    arm=rise(u,.117,.165)*rise(u,.234,.31)*zone(.876,.963,1.103,1.166)
    f[:,7,1]=.11*y*arm;f[:,7,2]=(z-(1.047-(u-.155)*.28))*.081*arm
    return f
def rot(j,angle,axis):
    c=np.cos(np.deg2rad(angle));s=np.sin(np.deg2rad(angle))
    m=np.eye(4);a=(axis+1)%3;b=(axis+2)%3
    m[a,a]=m[b,b]=c;m[a,b]=-s;m[b,a]=s
    m[:3,3]=centers[j]-m[:3,:3]@centers[j]
    return m
def pose(sign=0,step=0,twist=0,swing=0):
    trans={}
    for j,k in [(65,sign),(69,-sign)]:
        if step or twist:
            for idx in range(j,j+4):trans[idx]=rot(j,k*step,0)@rot(j,k*twist,2)
    if swing:
        for j in (59,62):
            for idx in range(j,j+3):trans[idx]=rot(j,sign*swing,0)
    return trans
def skin(p,i,b,xf):
    x=p.copy()
    for j,mat in xf.items():
        influence=((i==j)*b).sum(1)
        use=influence>0
        x[use]+=influence[use,None]*(p[use]@(mat[:3,:3]-np.eye(3)).T+mat[:3,3])
    return x
def unit(p):return p/np.maximum(np.linalg.norm(p,axis=1)[:,None],1.e-12)
def dot(a,b):return np.einsum('ij,ij->i',a,b)
def normals(x,tri):
    a,b,c=x[tri].transpose(1,0,2)
    fn=np.cross(b-a,c-a)
    nn=np.zeros_like(x)
    for k in range(3):np.add.at(nn,tri[:,k],fn)
    return unit(nn)
def sample(x,tri):
    a,b,c=x[tri].transpose(1,0,2)
    return np.stack([(a+b+c)/3,(a+b)/2,(b+c)/2,(c+a)/2],1).reshape(-1,3)
class Scene:
    def __init__(self,settings,xf):
        self.settings=settings
        self.xf=xf
        self.points=self.transform(v,ids,w,fv)
        self.scene=rc.EmbreeScene()
        self.mesh=TriangleMesh(self.scene,self.points.astype('f'),t.astype('i'))
    def transform(self,x,i,b,f):
        if np.any(self.settings):x=x+np.einsum('ijk,j->ik',f,self.settings)
        return skin(x,i,b,self.xf)
    def gaps(self,x,norm,depth=.021):
        r=self.scene.run((x+norm*depth).astype('f'),(-norm).astype('f'),output=1)
        ok=(r['primID']>=0)&(dot(unit(r['Ng']),norm)>.58)
        return np.where(ok,r['tfar']-depth,.1)
fv=figure(v)
def cases():
    yield 'rest',np.zeros(8),{}
    for sign in [1,-1]:
        yield 'turn'+str(sign),np.zeros(8),pose(sign,14,24,3)
        yield 'walk'+str(sign),np.zeros(8),pose(sign,30,6,3)
        for axis in (0,2,3,4,5,6,7):
            yield str(axis)+'/'+str(sign),np.eye(8)[axis]*sign,{}
        yield 'all'+str(sign),np.ones(8)*sign,{}
        yield 'mixed'+str(sign),np.array([1,0,-1,1,1,-1,1,-1])*sign,pose(sign,24,18,3)
if __name__=='__main__':
    scenes={key:Scene(z,xf) for key,z,xf in cases()}
    for key in ('r452527','r451676'):
        r=read(A/'GearBake/Meshes/Roxanne/Local'/(key+'.gearpart'))
        x,i,b,tri=load(r);f=figure(x)
        print(key,x.min(0),x.max(0),[(j,round(b[i==j].sum())) for j in np.unique(i)])
        for label,s in scenes.items():
            y=s.transform(x,i,b,f)
            xyz=sample(y,tri)
            direction=unit(sample(normals(y,tri),tri))
            d=s.gaps(xyz,direction)
            if label=='rest':
                valid=(d<.022)&(d>-.003)
                print('Valid',valid.sum(),'of',len(valid),'percentiles',np.round(np.percentile(d[valid],[0,5,25,50,90])*1000,3))
            print(label,*(int(((d<mm*.001)&valid).sum()) for mm in [0,-.5,-1.5]),round(d[valid].min()*1000,2),'rear',int((valid&(d<-.0005)&(xyz[:,1]>.01)).sum()))

