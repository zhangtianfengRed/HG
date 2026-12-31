from pack import readpart,load,target
from model import *
from refine import bend
import texture2ddecoder,zlib
rox=A/'StreamingAssets/Roxanne'
catalog=load(rox/'catalog.json')
tex=next(t for t in catalog['textures'] if t['id']=='sharedassets1.assets:991')
with (rox/'textures.rxb').open('rb') as f:
    f.seek(tex['offset'])
    alpha=np.frombuffer(texture2ddecoder.decode_bc3(zlib.decompress(f.read(tex['length']),-15),2048,2048),'u1').reshape(2048,2048,4)[:,:,3]
original,origfaces=readpart(rox,next(x for x in catalog['meshes'] if x['id']=='r451470'))
def signature(d,face):
    return tuple(sorted(d[i,:16].astype('<f4').tobytes() for i in face))
oldfaces={signature(original,face) for face in np.vstack(origfaces)}
evidence=[]
def pose(side):
    result=np.broadcast_to(np.eye(4),(78,4,4)).copy()
    def rotate(bone,indices,angle,axis):
        pivot=np.linalg.inv(bp[bones.index(bone)])[:3,3]
        u=math.radians(angle*side);a=cos(u);b=sin(u)
        r=np.array([[1,0,0],[0,a,-b],[0,b,a]]) if axis==0 else np.array([[a,0,b],[0,1,0],[-b,0,a]])
        result[indices,:3,:3]=r
        result[indices,:3,3]=pivot-r@pivot
    rotate('Spine',[1,2,3,4,*range(17,65)],7,1)
    rotate('UpperLeg_L',list(range(65,69)),17,0)
    rotate('UpperLeg_R',list(range(69,73)),-17,0)
    return result
rows=[]
def closest_sign(p,surface):
    # Check the exact closest point of each candidate triangular face and its edges.
    a,b,c=surface.v[surface.t].transpose(1,0,2)
    n=surface.normal
    delta=np.sum((p-a)*n,1)
    q=p-delta[:,None]*n
    inside=np.ones(len(a),bool)
    best=np.full(len(a),np.inf)
    for u,vv in [(a,b),(b,c),(c,a)]:
        edge=vv-u
        inside &= np.sum(np.cross(edge,q-u)*n,1)>=-1.e-12
        t=np.clip(np.sum((p-u)*edge,1)/np.maximum(1e-14,np.sum(edge**2,1)),0,1)
        best=np.minimum(best,norm(p-u-edge*t[:,None]))
    best[inside & (norm(n)>.9)]=abs(delta[inside & (norm(n)>.9)])
    j=np.argmin(best)
    return best[j]*np.sign(delta[j])
data=load(target/'catalog.json')
for sign in [0,1,-1]:
    transform=pose(sign)
    surface=Skin(bend(v,ix,w,transform),tri)
    for r in data['meshes']:
        if r['original']:continue
        d,sub=readpart(target,r)
        x=bend(d[:,:3],d[:,8:12].astype(int),d[:,12:16],transform)
        faces=np.vstack(sub)
        # Uniform subset from every panel, testing interiors as well as all three edge midpoints.
        a,b,c=x[faces[::max(1,len(faces)//1800)]].transpose(1,0,2)
        points=np.vstack([(a+b+c)/3,(a+b)/2,(b+c)/2,(c+a)/2])
        dist=surface.hit(points)[0]
        bad=(dist<-.0006)&(dist>-.018)
        for idx in np.flatnonzero(bad):dist[idx]=closest_sign(points[idx],surface)
        bad=(dist<-.0006)&(dist>-.018)
        if r['id'].startswith('a14-') and bad.any():
            sample=faces[::max(1,len(faces)//1800)]
            for idx in np.flatnonzero(bad):
                method,k=divmod(idx,len(sample));face=sample[k]
                ref=d[face,:5][[0,1,2] if method==0 else [(method-1)%3,method%3]].mean(0)
                u0,v0=np.floor(ref[3:]*2048).astype(int)%2048
                patch=alpha[np.ix_((v0+np.arange(-2,3))%2048,(u0+np.arange(-2,3))%2048)]
                evidence.append([r['id'],sign,round(dist[idx]*1000,3),round(min(abs(ref[2]-.578),abs(ref[2]-.838))*1000,3),
                                 int(signature(d,face) in oldfaces),int(patch.min()),int(patch.max())])
        rows.append([r['id'],r['supplier'],sign,len(points),int(bad.sum()),round(float(dist[bad].min())*1000,2) if bad.any() else 0])
    print('pose',sign,'hits',[(r[0],r[4]) for r in rows if r[2]==sign and r[4]],flush=True)
with (here/'poses.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f);writer.writerow(['mesh','source','pose','samples','suspect','worstMm']);writer.writerows(rows)
print('samples',sum(r[3] for r in rows),'suspects',sum(r[4] for r in rows))
with (here/'risk.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f);writer.writerow(['mesh','pose','signedMm','distanceFromSplitMm','originalTriangle','alphaMin','alphaMax']);writer.writerows(evidence)
if evidence:print('unchanged faces',sum(r[4] for r in evidence),'nearest seam mm',min(r[3] for r in evidence),'alpha >= cutoff',sum(r[5]>=128 for r in evidence))
