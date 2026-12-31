from tailoring import np,norm

def nearest(points,surface,with_faces=False):
    # All triangles within 20mm of each 16mm spatial cell, followed by exact face/edge distance.
    vert=surface.v[surface.t]
    low=vert.min(1);high=vert.max(1)
    cells,indices=np.unique(np.floor(points/.016).astype(int),axis=0,return_inverse=True)
    indices=indices.ravel()
    signed=np.ones(len(points))
    vec=np.zeros_like(points)
    faces=np.full(len(points),-1)
    for j,c in enumerate(cells):
        keep=np.flatnonzero(((low<=(c+1)*.016+.020)&(high>=c*.016-.020)).all(1))
        if not len(keep):continue
        a,b,k=vert[keep].transpose(1,0,2);n=surface.normal[keep]
        rows=np.flatnonzero(indices==j)
        for start in range(0,len(rows),128):
            ii=rows[start:start+128];p=points[ii,None,:]
            delta=np.einsum('ijk,jk->ij',p-a,n)
            inside=np.broadcast_to(norm(n)>.9,delta.shape).copy()
            best=np.full(delta.shape,np.inf)
            for u,q in ((a,b),(b,k),(k,a)):
                edge=q-u
                inside&=np.einsum('ijk,jk->ij',p-u,np.cross(n,edge))>=-1e-12
                t=np.clip(np.einsum('ijk,jk->ij',p-u,edge)/np.maximum(1e-15,np.sum(edge**2,1)),0,1)
                diff=p-u-t[:,:,None]*edge
                best=np.minimum(best,np.einsum('ijk,ijk->ij',diff,diff))
            best[inside]=delta[inside]**2
            idx=np.arange(len(ii)),np.argmin(best,1)
            # Re-evaluate the winning triangle for the actual displacement vector.
            u0,v0,w0=vert[keep[idx[1]]].transpose(1,0,2)
            closest=delta[idx][:,None]*n[idx[1]]
            missing=~inside[idx]
            bound=np.full(len(ii),np.inf)
            for startpt,endpt in ((u0,v0),(v0,w0),(w0,u0)):
                edge=endpt-startpt
                diff=points[ii]-startpt
                frac=np.clip(np.sum(diff*edge,1)/np.maximum(1e-15,np.sum(edge**2,1)),0,1)
                offset=diff-frac[:,None]*edge
                use=missing&(norm(offset)<bound)
                bound[use]=norm(offset[use])
                closest[use]=offset[use]
            vec[ii]=closest
            faces[ii]=keep[idx[1]]
            signed[ii]=np.sqrt(best[idx])*np.sign(delta[idx])
    if with_faces:return signed,vec,faces
    return signed,vec

