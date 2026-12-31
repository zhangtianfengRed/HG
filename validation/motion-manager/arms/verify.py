"""Read back fitted bundles and verify source identity, routing, and arm motion."""
from scan import arm, assets, curves, here, frames, sources
from bake import edits, packs, originals
import numpy as np
from pathlib import Path
from collections import Counter
import csv, re, hashlib, UnityPy

def read(p):return p.read_text(encoding='utf-8-sig')
def shell(u,s):
    shoulder,elbow,wrist=arm(u,s)
    def inside(a,b,start):
        # Closest point to a conservative elliptical torso, clipped to the
        # vertical region from the lower rib cage to shoulder height.
        p=a/[.066,1,.039]
        v=(b-a)/[.066,1,.039]
        vy=np.where(abs(v[:,1])<1e-10,1e-10,v[:,1])
        y0=(-.045-p[:,1])/vy
        y1=(.147-p[:,1])/vy
        lo=np.maximum(start,np.minimum(y0,y1))
        hi=np.minimum(1,np.maximum(y0,y1))
        xz=p[:,::2]
        d=v[:,::2]
        t=np.clip(-(xz*d).sum(1)/np.maximum(1e-12,(d*d).sum(1)),lo,hi)
        return np.where(lo<=hi,1-((xz+t[:,None]*d)**2).sum(1),-1)
    return np.maximum(inside(shoulder,elbow,.30),inside(elbow,wrist,0))

def unmodified(obj,allowed):
    # Compare untouched muscle keys exactly, not just a handful of sample times.
    m=obj['m_MuscleClip']
    idx={m['m_IndexArray'][k] for k in allowed}
    assert -1 not in idx
    d=m['m_Clip']['data']
    s=d['m_StreamedClip']
    raw=bytearray(np.asarray(s['data'],dtype='<u4').tobytes())
    for t,i,n in frames(raw):
        block=np.frombuffer(raw,dtype='<i',count=5*n,offset=i).reshape(n,5)
        for j in idx:
            if j<s['curveCount']:block[block[:,0]==j,1:]=0
    s['data']=raw
    a=d['m_DenseClip']
    arr=np.array(a['m_SampleArray']).reshape(a['m_FrameCount'],a['m_CurveCount'])
    for j in idx:
        m['m_ValueArrayDelta'][j]=None
        if j>=s['curveCount']:arr[:,j-s['curveCount']]=0
    a['m_SampleArray']=arr.tobytes()
    return obj

def verify():
    ward=read(assets/'Restored/SourceWardrobe.cs')
    mission=read(assets/'Restored/MissionsWardrobe.cs')
    stats=list(csv.DictReader((here/'screen.csv').open(encoding='utf-8-sig')))
    assert len(stats)==3536 and len({(x['source'],x['id'],x['side']) for x in stats})==3536
    print('Catalog entries:',{src:sum(x['source']==src for x in stats)//2 for src in sources})
    print('60 Hz samples:',sum(int(x['frames']) for x in stats)//2)
    print('Partial entries:',len({(x['source'],x['id']) for x in stats if int(x['missing'])}))
    summary=[]
    cabs=set()
    for src,fn,out,subset in packs():
        raw=originals(src)
        a,b=UnityPy.load(str(fn)),UnityPy.load(str(out))
        assert not set(b.file.files)&(set(a.file.files)|cabs)
        cabs.update(b.file.files)
        assert set(b.container)==set(subset)
        bundle=next(o.read_typetree() for o in b.objects if o.type.name=='AssetBundle')
        for path,entry in bundle['m_Container']:
            assert entry['asset']==bundle['m_PreloadTable'][entry['preloadIndex']]
        if src=='Missions':
            assert 'TextScriptImporter:' in read(Path(str(out)+'.meta'))
            assert 'driver && inventory==null && (info.id==' in mission
            assert 'Prefix+"ArmFit"' in mission and 'armFitBundle.Unload(true)' in mission
            routed=set(re.findall(r'info.id=="([^"]+)"',mission.split('driver && inventory==null && (')[1].split(')')[0]))
        else:
            block=ward.split('if(local!=null && source=="'+src+'"){')[1].split('}')[0]
            routed=set(re.findall(r'"([^"]+)"',block.split('UseArmFit("'+out.name+'"')[1].split(');')[0]))
        expected=set()
        print(src,out.name,hashlib.sha256(out.read_bytes()).hexdigest())
        for path,(i,clips) in subset.items():
            original=a.container[path].read_typetree()
            assert original==raw.objects[i].read_typetree()
            fit=b.container[path].read_typetree()
            assert b.container[path].read().m_Name==original['m_Name']
            m=fit['m_MuscleClip']
            dur=m['m_StopTime']
            for c in clips:
                if any(lo<c.get('finish',0) and hi>c['begin'] for side,lo,hi,*_ in edits[i]) or not c.get('finish'):
                    expected.add(c['id'])
            t=np.linspace(0,dur,int(np.ceil(dur*120))+1)
            if i==1897: # Very fast transition between two 30 Hz keys.
                t=np.unique(np.r_[t,np.linspace(81.03,81.085,111)])
            x=curves(original)[0](t)
            y=curves(fit)[0](t)
            allowed={j+(81 if side=='L' else 90) for side,lo,hi,*delta in edits[i] for j,dv in enumerate(delta) if dv}
            assert unmodified(original,allowed)==unmodified(fit,allowed)
            delta=y-x
            assert np.max(abs(delta))<.45
            if m['m_LoopTime']:assert np.allclose(delta[0],delta[-1],atol=1e-5)
            for s in (0,1):
                region=np.max(abs(delta[:,9*s:9*s+9]),axis=1)>1e-6
                if not region.any():continue
                before=shell(x,s)
                after=shell(y,s)
                assert np.max(abs(np.diff(delta[:,s*9:s*9+9],axis=0)))<.026
                old=int(((before>0)&region).sum())
                new=int(((after>0)&region).sum())
                more=int(((before<=0)&(after>0)&region).sum())
                row=[src,i,fit['m_Name'],'LR'[s],len(t),old,new,more,round(after[region].max(),3)]
                summary.append(row)
                print(*row[1:])
        assert expected==routed,(expected,routed)
    with (here/'results.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow('source id clip side times old new introduced peak'.split())
        w.writerows(summary)
    print('Changed-side samples, estimated torso hits before, after, new:',np.array([r[4:8] for r in summary]).sum(0))
    assert all(r[5]>r[6] and r[7]==0 for r in summary)
    print('All other channels, arm lengths, events, ranges and loop settings preserved. Static estimates only.')
if __name__=='__main__':verify()
