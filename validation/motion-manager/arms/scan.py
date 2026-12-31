"""Offline chest-space arm screening on the actual GearLab playback ranges."""
from pathlib import Path
import collections, csv, json, struct, sys
import numpy as np
import UnityPy, yaml
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
from build import assets, stream, catalog
sources=('HypnoWorker','Roxanne','LoveHotel','NTRMaster','LoveRoom','Missions')
avatarfile=assets/'zzz-externalencryptasset/trial/selestia/ManustiaAvatar.asset'
avatar=yaml.safe_load('\n'.join(avatarfile.read_text(encoding='utf8').splitlines()[3:]))['Avatar']['m_Avatar']['m_Human']['data']
bones=np.frombuffer(bytes.fromhex(avatar['m_HumanBoneIndex']),'<i')
sk=avatar['m_Skeleton']['data']
def vec(t): return np.array(list(t.values()))

def quat(q):
    x,y,z,w=(q/np.linalg.norm(q,axis=-1,keepdims=True)).T
    return np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),
                     2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),
                     2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1).reshape((*q.shape[:-1],3,3))

def arm(vals,side):
    """Approximate swing-twist FK from shoulder to wrist in Chest space."""
    rot=np.eye(3)
    pts=[np.zeros(3)]
    u=vals[:,9*side:9*side+9]
    for i,ms in zip(range(12+side,20,2),[(None,1,0),(4,3,2),(6,None,5),None]):
        j=bones[i]
        pose=avatar['m_SkeletonPose']['data']['m_X'][j]
        pts.append(pts[-1]+rot@vec(pose['t']))
        if ms is None: break
        k=sk['m_AxesArray'][sk['m_Node'][j]['m_AxesId']]
        v=np.stack([np.zeros(len(u)) if a is None else u[:,a] for a in ms],1)
        lo,hi=map(vec,(k['m_Limit']['m_Min'],k['m_Limit']['m_Max']))
        x,y,z=(vec(k['m_Sgn'])*np.abs(v)*np.where(v>=0,hi,lo)).T/2
        zero=np.zeros_like(x)
        swing=quat(np.stack([zero,np.tan(y),np.tan(z),zero+1],1))
        twist=quat(np.stack([np.sin(x),zero,zero,np.cos(x)],1))
        rot=rot@quat(vec(k['m_PreQ']))@swing@twist@quat(vec(k['m_PostQ'])).T
    return pts[2:]

def frames(raw):
    i=0
    while i<len(raw):
        t,n=struct.unpack_from('<fi',raw,i)
        assert n>=0
        yield t,i+8,n
        i+=8+n*20
    assert i==len(raw)

def curves(o):
    m=o['m_MuscleClip']
    d=m['m_Clip']['data']
    s=d['m_StreamedClip']
    raw=np.asarray(s['data'],dtype='<u4').tobytes()
    a=d['m_DenseClip']
    b=d['m_ConstantClip']['data']
    ns=s['curveCount']
    nd=a['m_CurveCount']
    keys=m['m_IndexArray'][79:97]
    times=[]; blocks=[]
    for t,start,n in frames(raw):
        if t>=-1e-4 and np.isfinite(t) and n:
            times.append((t,n))
            blocks.append(np.frombuffer(raw,'<f',count=n*5,offset=start).reshape(-1,5))
    tracks={}
    if blocks:
        stamps=np.repeat([t for t,n in times],[n for t,n in times])
        data=np.concatenate(blocks)
        indices=data[:,0].view('<i')
        for j in keys:
            if 0<=j<ns:
                mask=indices==j
                tracks[j]=(stamps[mask],data[mask,1:].astype(float))
    def sample(t):
        out=np.zeros((len(t),18))
        for i,j in enumerate(keys):
            if j<0:continue
            if j<ns:
                ts,co=tracks[j]
                k=np.maximum(0,ts.searchsorted(t,'right')-1)
                u=np.maximum(0,t-ts[k])
                x,y,z,v=co[k].T
                out[:,i]=np.where(np.isfinite(z),((x*u+y)*u+z)*u+v,v)
            elif j<ns+nd:
                vals=a['m_SampleArray'][j-ns::nd]
                out[:,i]=np.interp((t-a['m_BeginTime'])*a['m_SampleRate'],np.arange(len(vals)),vals)
            else:out[:,i]=b[j-ns-nd]
        assert np.isfinite(out).all()
        return out
    return sample,keys

def groups(src):
    g=collections.defaultdict(lambda:collections.defaultdict(list))
    for cid,c in catalog(src).items():
        if src=='Missions':
            if 'slot' in c: fn,path=assets/'Resources/MissionsPlus/ExtraClips.bytes','assets/probeslots/'+c['slot']+'.anim'
            else: fn,path=assets/'Resources/Missions/Motions.bytes',c['name']
        else: fn,path=stream/src/c['file'],c['path']
        g[fn][path].append(c)
    return g

def measure(src,clip,t,u,keys,side):
    shoulder,elbow,wrist=arm(u,side)
    mid=(shoulder+elbow)/2
    inward=elbow[:,0]*(1 if side==0 else -1)
    vs=u[:,9*side+2:9*side+5]
    extreme=np.abs(vs).max(axis=1)
    # Elbow across the centre AND upper arm through the interior of the chest.
    depth=np.maximum(np.abs(mid[:,2])/.066,np.abs(mid[:,1]-.104)/.085)
    bad=(inward>0)&(depth<1)
    # Exclude the shoulder socket, then check both arm segments against
    # the conservative interior of the torso (bind pose, Chest space).
    def inside(a,b,start):
        p=a[:,None,:]+(b-a)[:,None,:]*np.linspace(start,1,13)[None,:,None]
        x,y,z=p.transpose(2,0,1)
        return np.minimum.reduce([1-(x/.066)**2-(z/.039)**2,(.147-y)/.030,(y+.045)/.030]).max(1)
    upper=inside(shoulder,elbow,.30)
    lower=inside(elbow,wrist,0)
    score=np.maximum(upper,lower)
    idx=np.argmax(score) if score.max()>0 else np.argmax(inward-.09*depth)
    return [src,clip['id'],clip['name'],'LR'[side],len(t),keys[side*9:side*9+9].count(-1),
            round(t[idx],4),round(inward.max()*1000,1),round(bad.mean(),5),round(extreme.max(),3),
            round((extreme>1.25).mean(),4),*np.round(vs[idx],3),*np.round(elbow[idx]*1000,1),*np.round(wrist[idx]*1000,1),
            round(upper.max(),4),round(lower.max(),4),int((score>0).sum()),round((score>0).mean(),6)]
def run():
    with (here/'screen.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow('source id name side frames missing time cross_mm risk max_abs extreme up front twist ex ey ez wx wy wz upper lower hits fraction'.split())
        for src in sources:
            count=0
            for fn,entries in groups(src).items():
                env=UnityPy.load(str(fn))
                refs=env.container
                if fn.name=='Motions.bytes':refs={r.read().m_Name:r for r in refs.values()}
                for path,clips in entries.items():
                    obj=refs[path].read_typetree()
                    m=obj['m_MuscleClip']
                    sample,keys=curves(obj)
                    for c in clips:
                        lo=c.get('begin',0);hi=c.get('finish',0) or m['m_StopTime']-m['m_StartTime']
                        assert 0<=lo<=hi
                        t=np.linspace(lo,hi,max(2,int(np.ceil((hi-lo)*60))+1))
                        u=sample(t+m['m_StartTime'])
                        for side in (0,1):w.writerow(measure(src,c,t,u,keys,side))
                        count+=1
                f.flush()
                print(src,fn.name,count,flush=True)
if __name__=='__main__':run()
