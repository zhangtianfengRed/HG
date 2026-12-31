from probe import *
from functools import lru_cache
import hashlib, struct

def tests(full=False,crossing=False):
    yield 'rest',np.zeros(8),{},0,0
    for sign in [1,-1]:
        for name,step,twist,seat,axis in [('turn',14,24,18,2),('walk',30,6,7,0),('yaw',0,0,32,2),('bend',0,0,28,0)]:
            mat=pose(sign,step,twist,3)
            for j in (73,75):mat[j]=rot(j,sign*seat,axis)
            yield name+str(sign),np.zeros(8),mat,0,0
        if crossing:
            for twist in (12,23):
                for side in (-1,1):
                    for axis in (0,2):
                        mat=pose(sign,31,twist,3)
                        for j in (73,75):mat[j]=rot(j,side*18,axis)
                        yield 'mixedStrong'+str((sign,side,axis,twist)),np.array([0,1,.5,1,.5,.3,0,0]),mat,0,0
        for axis in (0,2,3,4,5,6,7):
            yield 'axis'+str(axis)+'/'+str(sign),np.eye(8)[axis]*sign,{},0,0
        yield 'all'+str(sign),np.ones(8)*sign,{},0,0
        yield 'mixed'+str(sign),np.array([1,0,-1,1,1,-1,1,-1])*sign,pose(sign,24,18,3),0,0
        torso=pose(sign,0,0,3.5)
        for joint,k in [(18,sign),(39,-sign)]:
            for child in range(joint,joint+20):torso[child]=rot(joint,k*18,0)
        yield 'reach'+str(sign),np.array([1,0,0,0,0,.7,-1,1])*sign,torso,0,0
        for a,b in [(sign,0),(0,sign)]:
            yield 'fabric%d/%d'%(a,b),np.zeros(8),{},a,b
        if full:
            for k in range(3):
                mat=pose(sign,19+5*k,10+4*k,2.5)
                for j in (73,75):mat[j]=rot(j,-sign*16,k)
                yield 'check%d/%d'%(k,sign),np.array([.65,1,-.8,.7,-.6,1,-1,.75])*sign,mat,.55*sign,-.4*sign

@lru_cache(None)
def scenes(full,crossing=False):
    return [(name,Scene(f,xf),a,b) for name,f,xf,a,b in tests(full,crossing)]

def fabric(x,role):
    if not role:return None
    low=x[:,2].min();high=x[:,2].max()
    pinned=min(.93 if role=='Shirt' else .785,high-.035)
    if high-low<.105 or low>.90 or high<.55 or pinned-low<.05:return None
    a,y,h=x.T
    radius=np.sqrt(.72*a*a+y*y)
    amount=rise(radius,.116,.205)*rise(abs(a),.36,.245)*rise(h,pinned,low)*dict(Shirt=.007,Coat=.022).get(role,.029)
    amount[amount<.00001]=0
    if not amount.any():return None
    side=np.stack([-y,a,np.zeros_like(y)],1)*(amount/np.maximum(radius,1.e-8))[:,None]
    trail=np.stack([np.zeros_like(y),amount,-.32*amount],1)
    return side,trail

def topology(x,tri):
    # Weld UV twins strictly for analysis. Keep every open and nonmanifold edge fixed.
    _,ix=np.unique(np.round(x,6),axis=0,return_inverse=True);ix=ix.flatten()
    edges=np.sort(np.concatenate([ix[tri[:,[k,(k+1)%3]]] for k in range(3)]),axis=1)
    unique,count=np.unique(edges,axis=0,return_counts=True)
    border=np.zeros(len(x),bool);border[unique[count!=2].flatten()]=True
    base=normals(x,tri)
    nn=np.zeros_like(x);np.add.at(nn,ix,base)
    return ix,border[ix],unit(nn[ix])

def contact(x,norm):
    scene=scenes(False)[0][1]
    r=scene.scene.run((x+.009*norm).astype('f'),(-norm).astype('f'),output=1)
    d=r['tfar']-.009
    ok=(r['primID']>=0)&(dot(unit(r['Ng']),norm)>.66)&(d>-.001)&(d<.021)
    indices=t[r['primID']]
    uv=np.stack([1-r['u']-r['v'],r['u'],r['v']],axis=1)
    return ok,indices,uv

def transfer(ii,b,f,indices,uv):
    # Project the body's four-influence skinning and the seven non-scale morphs
    # at the same barycentric coordinates. Never move the reference surface.
    bone=np.zeros((len(ii),78))
    for k in range(3):
        j=indices[:,k]
        for l in range(w.shape[1]):
            bone[np.arange(len(j)),ids[j,l]]+=uv[:,k]*w[j,l]
    order=np.argsort(-bone,axis=1)[:,:4]
    wt=np.take_along_axis(bone,order,axis=1)
    wt/=np.maximum(wt.sum(axis=1,keepdims=True),1.e-8)
    return order.astype('u1'),wt,np.einsum('ijkm,ij->ikm',fv[indices],uv)

def evaluate(x,i,b,tri,f,wind,full,crossing):
    result={}
    for name,scene,a,h in scenes(full,crossing):
        if wind is None and name.startswith('fabric'):continue
        if name.startswith('axis') and not f[:,int(name[4])].any():continue
        if not np.any(scene.settings) and not a and not h and scene.xf and not np.isin(i,list(scene.xf)).any():
            if x[:,2].min()>.88 and name.startswith(('yaw','bend')):continue
        y=scene.transform(x if wind is None or not (a or h) else x+a*wind[0]+h*wind[1],i,b,f)
        direction=unit(sample(normals(y,tri),tri))
        result[name]=scene.gaps(sample(y,tri),direction).reshape(-1,4)
    return result

def stats(d,valid):
    return np.array([(np.sum((x<-.00025)&valid),np.sum((x<-.0015)&valid),np.sum(np.maximum(0,-x[valid])*1000)) for x in d.values()])
def improves(u,h):
    return bool((h[:,:2]<=u[:,:2]).all() and (h[:,2]<=u[:,2]+.01).all()
                and h[:,0].sum()<u[:,0].sum() and h[:,2].sum()<u[:,2].sum())

def shorts_blend(x,i,b,ii,bb,move):
    # Calibrated on the starter shorts. The waistband needs less transfer
    # than the seat crease. Keep a normalized, nonnegative four-bone palette.
    rows=np.flatnonzero(move)
    alpha=np.where(x[rows,2]>.739,.4,1.21)
    mix=np.zeros((len(rows),78))
    for k in range(4):
        mix[np.arange(len(rows)),i[rows,k]]+=(1-alpha)*b[rows,k]
        mix[np.arange(len(rows)),ii[rows,k]]+=alpha*bb[rows,k]
    mix=np.maximum(0,mix)
    jj=np.argsort(-mix,axis=1)[:,:4]
    ww=np.take_along_axis(mix,jj,axis=1)
    ii[rows]=jj;bb[rows]=ww/ww.sum(1,keepdims=True)

def solve(r,verbose=False,full=False,restricted=None):
    x,i,b,tri=load(r);f=figure(x)
    wind=fabric(x,r.get('fabric'))
    ix,locked,nn=topology(x,tri)
    if restricted is not None:
        boundary=np.zeros(len(x),bool)
        boundary[ix[tri[restricted]].flatten()]=True
        locked|=boundary[ix]
    ok,indices,uv=contact(x,nn)
    if not (ok&~locked).any():return
    # All faces incident to eligible vertices plus their normal support ring.
    use=np.any((ok&~locked)[tri],axis=1)
    ring=np.zeros(len(x),bool);ring[tri[use].flatten()]=True
    tri=tri[ring[tri].any(1)]
    starter=r['source']=='Roxanne' and r['part']['id']=='r452527'
    before=evaluate(x,i,b,tri,f,wind,full,starter)
    valid=(before['rest']>0)&(before['rest']<.021)
    def region(names):
        mask=np.zeros(len(tri),bool)
        for label,d in before.items():
            if label.startswith(names):mask|=np.any(valid&(d<-.00025),axis=1)
        use=np.zeros(len(x),bool);use[ix[tri[mask]].flatten()]=True
        return use[ix]&ok&~locked
    move=region(('turn','walk','yaw','bend','mixed','reach'))
    morph=region(('axis','all','mixed','reach'))
    pin=region(('fabric',))
    if not (move|morph|pin).any():return
    ii,bb,ff=transfer(i,b,f,indices,uv)
    i2=i.copy();b2=b.copy();f2=f.copy()
    i2[move]=ii[move];b2[move]=bb[move];f2[morph]=ff[morph]
    if starter:shorts_blend(x,i,b,i2,b2,move)
    wind2=None
    if wind is not None:
        wind2=tuple(o.copy() for o in wind)
        for offset in wind2:offset[pin]=0
    after=evaluate(x,i2,b2,tri,f2,wind2,full,starter)
    # When the full transfer fails the per-pose gate, retry with problem faces
    # and their seam twins frozen. Never accept a failed retry.
    for _ in range(2):
        if improves(stats(before,valid),stats(after,valid)):break
        reject=np.zeros(len(tri),bool)
        for name,d in after.items():
            old=before[name]
            danger=((d<-.00025)&(d<old-.00012))|((old<0)&(d>.035))
            reject|=((before['rest']<.021)&danger).any(1)
        frozen=np.zeros(len(x),bool);frozen[ix[tri[reject]].flatten()]=True
        reset=frozen[ix]&(move|morph|pin)
        if not reset.any():break
        for mask in (move,morph,pin):mask[reset]=False
        if not (move|morph|pin).any():return
        i2[reset]=i[reset];b2[reset]=b[reset];f2[reset]=f[reset]
        if wind2 is not None:
            for a,h in zip(wind2,wind):a[reset]=h[reset]
        after=evaluate(x,i2,b2,tri,f2,wind2,full,starter)
    st0=stats(before,valid);st1=stats(after,valid)
    if verbose:
        print('counts',len(x),ok.sum(),locked.sum(),move.sum(),morph.sum(),pin.sum())
        for k,u,h in zip(before,st0,st1):
            if u[0] or h[0]:print(k,u.round(2),h.round(2))
    return (move,morph,pin,i2,b2,f2,f,st0,st1,list(before))
if __name__=='__main__':
    for key in ('r452527','r451676'):
        r=read(A/'GearBake/Meshes/Roxanne/Local'/(key+'.gearpart'))
        solve(r,True,True)

