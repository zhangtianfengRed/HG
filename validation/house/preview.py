from surface import *
from embreex import rtcore_scene as rc
from embreex.mesh_construction import TriangleMesh
import sys
def normalize(x):
    return x/np.linalg.norm(x,axis=-1,keepdims=True)
def render(mode,W,H,S):
    upper=mode=='upper'
    plan=mode in ('upper','ground')
    atlas=np.asarray(Image.open(D/'KaedeAtlas.png'))
    indoor=mode in ('living','dining','washitsu','bedroom','study','hall','kids','wash')
    lightmap=np.asarray(Image.open(D/'InteriorLight.png'))
    furn=np.asarray(Image.open(D/'Furniture.png'))
    pts=[];coords=[];foliage=[];smooth=[]
    def add(c,p,t,n):
        pts.append(p)
        coords.append(t)
        foliage.append(c.startswith('bot'))
        smooth.append(n)
    for name,faces in data.items():
        if indoor and name.startswith('Garden'):continue
        if plan and not (name.startswith(mode.title()+'/') or upper and name=='Ground/Stairs'):continue
        for i,(c,v) in enumerate(faces):
            tex=uv_for(name,i,c,v)
            ns=interiors.softNormals.get((name,i),[(0,0,0)]*4)
            add(c,v[:3],tex[:3],ns[:3])
            if len(v)==4:add(c,[v[0],v[2],v[3]],[tex[0],tex[2],tex[3]],[ns[0],ns[2],ns[3]])
    cut=len(pts)
    for name,(V,I) in furniture.items():
        if plan and not name.startswith(mode.title()+'/'):continue
        pts.extend(V[I,:3]);coords.extend(V[I,6:]*.5);smooth.extend(V[I,3:6]);foliage.extend([False]*len(I))
    smooth=np.asarray(smooth,'f')
    pts=np.array(pts,'f')
    coords=np.array(coords,'f')*SIZE
    foliage=np.array(foliage)
    sc=rc.EmbreeScene()
    tri=TriangleMesh(sc,pts.reshape(-1,3),np.arange(pts.size//3,dtype='i').reshape(-1,3))
    rooms={
        'living':((-4.109,3.544,1.737),(-2.27,1.25,1.49),1.832),
        'wash':((1.39,6.641,1.88),(3.6,6.337,1.34),1.596),
        'dining':((-1.676,3.069,1.99),(-2.745,5.43,1.74),1.85),
        'washitsu':((1.53,3.11,1.74),(2.97,.53,1.29),1.84),
        'bedroom':((-1.34,.47,4.58),(-2.90,2.722,4.351),1.87),
        'study':((1.51,2.77,4.65),(2.82,.16,4.34),1.84),
        'hall':((-.85,.27,1.99),(.19,3.05,1.83),1.56),
        'kids':((-1.56,4.02,4.71),(-2.83,6.34,4.35),1.87)}
    if mode in rooms:
        cam,center,fov=rooms[mode]
        vec=np.subtract(cam,center);dist=np.linalg.norm(vec);width=dist*fov
    elif mode=='front': center=(0,1.62,2.53);vec=(.45,-1,.406);width=19.85;dist=34
    elif mode=='back':center=(0,2,2.55);vec=(-.68,1,.56);width=21;dist=36
    elif plan:center=(0,2.78,4.45 if upper else 1.55);vec=(.13,-.42,1.89);width=15.64;dist=34
    elif mode=='entry':center=(-.36,-.44,1.65);vec=(.23,-1,.01);width=6.55;dist=4.0
    else:center=(0,.3,3.3);vec=(.22,-1,-.087);width=18.25;dist=19
    view=unit(np.array(vec));right=unit(np.cross([0,0,1],view));up=unit(np.cross(view,right))
    eye=center+view*dist
    rng=np.random.default_rng(26)
    sun=unit(np.array([.59,-.65,1.05] if mode!='back' else [-.61,.73,1]))
    canvas=np.empty((H,W,3),'f')
    for row in range(0,H,136):
        yy,xx=np.mgrid[row:min(row+136,H),0:W].reshape(2,-1)
        screen=((xx-W*.5+.5)[:,None]*right-(yy-H*.5+.5)[:,None]*up)*(width/W)
        dr=normalize(screen-view*dist).astype('f')
        eyePos=np.tile(eye,(len(dr),1)).astype('f')
        res=sc.run(eyePos,dr,output=1)
        ok=res['primID']>=0
        bg=np.array([.74,.842,.9])+(yy/H)[:,None]*[.186,.11,.032]
        if not plan:
            ground=eye+dr*((-.288-eye[2])/np.minimum(dr[:,2:],-.001))
            near=dr[:,2]<-.025
            if near.any():
                sp=ground[near].astype('f')
                light=np.tile(sun,(len(sp),1)).astype('f')
                vis=sc.run(sp,light)<0
                bg[near]*=(.87+.13*vis[:,None])
        if np.any(ok):
            d=dr[ok];p=(eye+d*res['tfar'][ok,None]).astype('f')
            n=normalize(res['Ng'][ok])
            n[(n*d).sum(1)>0]*=-1
            ids=res['primID'][ok]
            uv=coords[ids]
            uv=uv[:,0]+(uv[:,1]-uv[:,0])*res['u'][ok,None]+(uv[:,2]-uv[:,0])*res['v'][ok,None]-.5
            u,v=uv.astype(int).T
            a,b=(uv-uv.astype(int)).T[:,:,None]
            tex=(atlas[v,u]*(1-a)+atlas[v,u+1]*a)*(1-b)+(atlas[v+1,u]*(1-a)+atlas[v+1,u+1]*a)*b
            src=ids>=cut
            tex[src]=furn[v[src],u[src]]
            light=lightmap[v,u].astype('f')/255
            light[src]=0
            col=(tex.astype('f')/255)**2.2
            p+=n*.001
            ns=smooth[ids]
            mask=np.linalg.norm(ns[:,0],axis=1)>.1
            interp=ns[:,0]+(ns[:,1]-ns[:,0])*res['u'][ok,None]+(ns[:,2]-ns[:,0])*res['v'][ok,None]
            n[mask]=normalize(interp[mask])
            n[(n*d).sum(1)>0]*=-1
            leaves=foliage[ids]
            n[leaves]=normalize(n[leaves]*.46+[0,0,1])
            ao=np.zeros(len(n),'f')
            shadows=np.zeros(len(n),'f')
            for j in range(S):
                rays=normalize(rng.standard_normal(p.shape,dtype='f'))
                rays=normalize(rays+n)
                hit=sc.run(p,rays,output=1)
                ao+=np.maximum(0,1-hit['tfar']/1.68)**2
            for j in range(max(2,S//3)):
                rays=normalize(sun.astype('f')+rng.standard_normal(p.shape,dtype='f')*.029)
                shadows+=sc.run(p,rays)<0
            occ=(1-.50*ao/S)[:,None]
            if indoor:
                occ=(1-.43*np.maximum(0,ao/S-.32))[:,None]
            occ[leaves]=.975
            shadows[leaves]=.6*shadows[leaves]+.32*max(2,S//3)
            ndl=np.maximum(n@sun,0)[:,None]
            sky=(.76+.24*n[:,2:])*(.5 if not plan else .706)
            amb=sky*[.81,.939,1.16]*occ**1.52+np.maximum(.0,-n[:,2:])*[.176,.11,.07]*occ
            lit=ndl*shadows[:,None]/max(2,S//3)*[1.20,1.084,.88]*occ**.38
            if indoor:
                upperRoom=mode in ('study','kids','bedroom')
                ceiling=5.63 if upperRoom else 2.74
                a=np.array([2.67 if mode in ('washitsu','study','wash') else -2.78,5.16 if mode in ('kids','dining','wash') else 1.48,ceiling])
                b=np.array([-4.36 if mode not in ('washitsu','study') else 4.36,1.41,ceiling-.86])
                shade=np.maximum(0,(n*normalize(a-p)).sum(1,keepdims=True))
                bounce=np.maximum(0,(n*normalize(b-p)).sum(1,keepdims=True))
                occ=(1-.615*ao/S)[:,None]
                amb=occ**1.42*((.327+.085*n[:,2:])*[.94,.964,1.11]+shade*[.51,.37,.26]+bounce*[.192,.236,.33])
            c=col*(amb+lit)+light**2.2
            c=np.where(c>.78,.78+.22*(1-np.exp(-np.maximum(0,c-.78)/.25)),c)
            bg[ok]=np.clip(c,0,1)**(1/2.18)
        canvas[row:row+136]=bg.reshape(-1,W,3)
    im=Image.fromarray(np.uint8(canvas.clip(0,1)*255+.5))
    if W>=2000: im=im.resize((W//2,H//2),Image.Resampling.LANCZOS)
    im.save(D/(mode+'.png'))
    print(mode,len(pts),flush=True)
if __name__=='__main__':
    for m in sys.argv[2:]:
        w=int(sys.argv[1]);render(m,w,int(w*.8),16 if w>1800 else 5)
