from surface import *
def world(j):
    x,y,z,w=j['rot']
    a=np.eye(4)
    a[:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
                     [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
                     [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])*j['scale']
    a[:3,3]=j['pos']
    return a
def legpose(rig):
    # Deterministic geometry stress case. This is neither an animation playback nor an engine test.
    g=[];deform=[]
    for j in rig['joints']:
        p=j['parent']
        rest=(g[p]@world(j)) if p>=0 else world(j);g.append(rest)
        parent=deform[p] if p>=0 else np.eye(4)
        angle={'UpperLeg_L':-27,'UpperLeg_R':12,'LowerLeg_L':45,'LowerLeg_R':8,'Foot_L':-8,'Chest':8}.get(j['drive'],0)
        if angle:
            sn,co=np.sin(np.deg2rad(angle)),np.cos(np.deg2rad(angle))
            r=np.array([[1,0,0],[0,co,-sn],[0,sn,co]])
            d=np.eye(4);d[:3,:3]=r;d[:3,3]=rest[:3,3]-r@rest[:3,3];parent=parent@d
        deform.append(parent)
    return np.stack(deform)

def area_fraction(x,t,d):
    tr=x[t];w=norm(np.cross(tr[:,1]-tr[:,0],tr[:,2]-tr[:,0]))
    return float(w[d<-.0015].sum())/max(.00000001,float(w.sum()))
def faces(surface,x,t,smooth,limit):
    # Correct the interior of large triangles crossing a convex region despite their vertices clearing it.
    y=x.copy()
    d,n,_=surface.hit(y[t].mean(1))
    initial=best=area_fraction(x,t,d);winner=x
    if best<.001:return x
    for _ in range(3):
        use=(d<.0004)&(d>-.018)
        if not np.any(use):break
        corr=n[use]*np.clip(.0014-d[use],0,.007)[:,None]
        a=t[use].ravel()
        count=np.maximum(1,np.bincount(a,minlength=len(x)))
        adjust=np.stack([np.bincount(a,np.repeat(k,3),minlength=len(x))/count for k in corr.T],1)
        shift=smooth(y+adjust-x,.36)
        shift*=np.minimum(1,limit/np.maximum(norm(shift),1e-9))[:,None]
        y=x+shift
        d,n,_=surface.hit(y[t].mean(1))
        value=area_fraction(y,t,d)
        if value<best:best=value;winner=y
    return winner
def bend(x,bi,w,pose):
    m=sum(pose[bi[:,i],:3]*w[:,i,None,None] for i in range(4))
    return np.einsum('ijk,ik->ij',m[:,:,:3],x)+m[:,:,3]
def follow_skin(body,v,t,skin_ids,skin_w,posed_body,x,tri,pose,q,ix,w):
    # Use barycentric skin weights only for close fabric where a knee bend exposes a mismatch.
    ids=np.array(q['palette'])[ix]
    def test(bi,bw):
        y=bend(x,bi,bw,pose)
        d=posed_body.hit(y[tri].mean(1))[0]
        return area_fraction(y,tri,d)
    old=test(ids,w)
    if old<.006:return None
    dist,_,f=body.hit(x)
    blend=np.clip((.026-abs(dist))/.016,0,1)
    faces=t[f];a,b,c=np.moveaxis(v[faces],1,0)
    u=b-a;h=c-a;p=x-a;uu=dot(u,u);hh=dot(h,h);uh=dot(u,h)
    denom=np.maximum(1e-18,uu*hh-uh*uh)
    f1=(hh*dot(u,p)-uh*dot(h,p))/denom
    f2=(uu*dot(h,p)-uh*dot(u,p))/denom
    bc=np.clip(np.stack([1-f1-f2,f1,f2],1),0,1);bc/=np.maximum(bc.sum(1,keepdims=True),1e-8)
    candidates=np.zeros((len(x),len(pose)),dtype=np.float32)
    rows=np.arange(len(x))[:,None]
    for i in range(3):np.add.at(candidates,(rows,skin_ids[faces[:,i]]),skin_w[faces[:,i]]*(blend*bc[:,i])[:,None])
    np.add.at(candidates,(rows,ids),w*(1-blend[:,None]))
    bones=np.argsort(-candidates,axis=1)[:,:4];weights=candidates[rows,bones]
    weights/=np.maximum(weights.sum(1,keepdims=True),1e-8)
    bones=np.where(weights>0,bones,bones[:,0:1])
    new=test(bones,weights)
    if new>old*.65:return None
    palette,indices=np.unique(bones.ravel(),return_inverse=True)
    return palette.tolist(),indices.astype('u1').tobytes()+weights.astype('<f4').tobytes(),round(old*100,4),round(new*100,4)

