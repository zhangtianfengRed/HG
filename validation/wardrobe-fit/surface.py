from body import *
def dot(a,b):return np.einsum('ij,ij->i',a,b)
def norm(v):return np.sqrt(dot(v,v))
def unit(v):return v/np.maximum(1e-10,norm(v))[:,None]
class Skin:
    # Three orthogonal raster indexes. A pixel stores actual candidate face ids at all visible depths.
    def __init__(self,v,t,step=.00175):
        self.lo=v.min(0)-step*2;self.step=step;self.v=v;self.t=t
        a,b,c=np.moveaxis(v[t],1,0);n=np.cross(b-a,c-a)
        self.normal=unit(n);self.maps=[]
        for k in range(3):self.maps.append(self.raster(k))
    def raster(self,k):
        axes=[(k+1)%3,(k+2)%3]
        g=(self.v[:,axes]-self.lo[axes])/self.step
        x,y=g.T
        tr=self.t
        high=np.floor(g[tr].max(1)).astype(int);low=np.ceil(g[tr].min(1)).astype(int)
        size=high-low+1
        count=np.where((np.abs(self.normal[:,k])>.035)&(size.min(1)>0),size.prod(1),0)
        h,w=high.max(0)+3
        rows=[]
        for ix in np.array_split(np.flatnonzero(count),int(count.sum()/420000)+1):
            if not len(ix):continue
            f=np.repeat(ix,count[ix]);offset=np.arange(len(f))-np.repeat(count[ix].cumsum()-count[ix],count[ix])
            u=offset%size[f,0]+low[f,0];v=offset//size[f,0]+low[f,1]
            i,j,l=tr[f].T
            dx=u-x[i];dy=v-y[i]
            bx=x[j]-x[i];by=y[j]-y[i];cx=x[l]-x[i];cy=y[l]-y[i]
            det=bx*cy-by*cx
            s=(dx*cy-dy*cx)/det;r=(dy*bx-dx*by)/det
            ok=(s>=0)&(r>=0)&(s+r<=1)
            rows.append(np.stack([(u*w+v)[ok],f[ok]],1))
        rows=np.vstack(rows);rows=rows[np.argsort(rows[:,0])]
        keys,pos,counts=np.unique(rows[:,0],return_index=True,return_counts=True)
        start=np.zeros(h*w,np.int32);start[keys]=pos
        n=np.zeros(h*w,np.int32);n[keys]=counts
        return axes,h,w,start,n,rows[:,1].astype(np.int32)
    def hit(self,p):
        if len(p)>24000:
            return tuple(np.concatenate(t) for t in zip(*(self.hit(p[i:i+24000]) for i in range(0,len(p),24000))))
        best=np.full(len(p),2.);tri=np.full(len(p),-1)
        ij=np.rint((p-self.lo)/self.step).astype(np.int32)
        for k,(axes,h,w,start,n,ids) in enumerate(self.maps):
            u,v=ij[:,axes].T;pixel=u*w+v
            pixel[(u<0)|(v<0)|(u>=h)|(v>=w)]=0
            count=n[pixel];pos=start[pixel]
            if not len(count):continue
            for lane in range(int(count.max())):
                sel=np.flatnonzero(count>lane)
                faces=ids[pos[sel]+lane]
                first=self.v[self.t[faces,0]]
                d=abs(dot(p[sel]-first,self.normal[faces])/self.normal[faces,k])
                ok=d<best[sel];local=sel[ok];best[local]=d[ok];tri[local]=faces[ok]
        # The signed plane distance is evaluated at the original query, not its raster coordinates.
        a,b,c=np.moveaxis(self.v[self.t[tri]],1,0)
        n=self.normal[tri]
        signed=dot(p-a,n)
        bad=(tri<0)|(best>.085)
        signed[bad]=1.;n[bad]=0.
        return signed,n,tri
def data(s):
    pack=Z/'staging'/s
    if not (pack/'rig.json').exists():pack=A/'StreamingAssets'/s/'Native'
    rig=json.loads(text(pack/'rig.json'))
    return pack,rig,(pack/'meshes.rxb').read_bytes(),(pack/'shapes.rxb').read_bytes()
def delta(q,buf,name,n):
    sh=next((x for x in q['shapes'] if x['name'].lower().endswith(name.lower()) or x['name'].lower().endswith((name+'Mesh').lower())),None)
    if sh is None:return np.zeros((n,3))
    return np.frombuffer(buf,'<f4',n*3,sh['offset']).reshape(n,3).astype(float)
def views(c):
    by={p:it for it in c['items'] for p in it['parts']}
    return by
def sample(v,t,cap=6000):
    vs=v[::max(1,len(v)//cap)]
    cent=v[t[::max(1,len(t)//cap)]].mean(1)
    return np.vstack([vs,cent])
if __name__=='__main__':
    import time
    tm=time.time()
    for s in srcs:
        pack,rig,mesh,shapes=data(s)
        skin=rig['parts'][0];v,_,_,_,t=readmesh(mesh,skin)
        print(s,len(v),len(t),flush=True)
        probe=Skin(v,t)
        print('skin',round(time.time()-tm,1),flush=True)
        by=views(cat(s))
        for q in rig['parts'][2:]:
            it=by[q['id']]
            if it['slot'] not in ('Underwear','Shoes','Bra'):continue
            x,_,_,_,tri=readmesh(mesh,q)
            p=sample(x,tri);d=probe.hit(p)[0]
            print(q['id'],it['name'],int(1000*np.mean(d<-.0015))/10,np.round(np.quantile(d,[.01,.5])*1000,1),flush=True)
        print('time',round(time.time()-tm,1))

