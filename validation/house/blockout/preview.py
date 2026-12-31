from house import *
from embreex import rtcore_scene as rc
from embreex.mesh_construction import TriangleMesh
import sys
def normalize(x):
    return x/np.linalg.norm(x,axis=-1,keepdims=True)
def render(mode,W,H,S):
    upper=mode=='upper'
    plan=mode in ('upper','ground')
    pts=[];colors=[]
    def add(c,p):
        pts.append(p)
        colors.append(list(rgb[c]))
    for name,faces in data.items():
        if plan and not (name.startswith(mode.title()+'/') or upper and name=='Ground/Stairs'):continue
        for c,v in faces:
            add(c,v[:3])
            if len(v)==4:add(c,[v[0],v[2],v[3]])
    pts=np.array(pts,'f')
    colors=(np.array(colors,'f')/255)**2.2
    sc=rc.EmbreeScene()
    tri=TriangleMesh(sc,pts.reshape(-1,3),np.arange(pts.size//3,dtype='i').reshape(-1,3))
    if mode=='front': center=(0,1.62,2.53);vec=(.45,-1,.406);width=19.85;dist=34
    elif mode=='back':center=(0,2,2.55);vec=(-.68,1,.56);width=21;dist=36
    elif plan:center=(0,2.78,4.45 if upper else 1.55);vec=(.13,-.42,1.89);width=15.64;dist=34
    else:center=(0,1.47,2.72);vec=(-.29,-1,.214);width=18.4;dist=32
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
            col=colors[res['primID'][ok]]
            p+=n*.001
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
            occ=(1-.86*ao/S)[:,None]
            ndl=np.maximum(n@sun,0)[:,None]
            sky=(.76+.24*n[:,2:])*(.5 if not plan else .706)
            amb=sky*[.81,.939,1.16]*occ**1.52+np.maximum(.0,-n[:,2:])*[.176,.11,.07]*occ
            lit=ndl*shadows[:,None]/max(2,S//3)*[1.20,1.084,.88]*occ**.38
            c=col*(amb+lit)
            c+=np.maximum((col[:,0]-.98)*50,0)[:,None].clip(0,1)*col*.14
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
