"""Bake local, time-limited deltas into isolated clip bundles. No runtime rig edits."""
from scan import assets,stream,here,groups,frames,curves
from pathlib import Path
import numpy as np
import sys, json, uuid, struct, copy, csv, hashlib, UnityPy
proj=assets.parents[3]
def originals(src):
 if src=='Missions': p=proj/'secret-missions/extracted/sharedassets1.assets'
 else:
  folder,data,key={'LoveRoom':('love-room','LoveRoomPlayer_Data','sharedassets1.assets'),'HypnoWorker':('hypnoworker','HypnoWorker_Data','resources.assets')}[src]
  p=Path((proj/folder/'input/source.txt').read_text(encoding='utf-8-sig').strip())/data/key
 return UnityPy.Environment().load_file(str(p))

# clip ID -> side, start/end seconds, upper arm down/up, front/back, twist.
# The gesture and its ending share the same standing offset. The short loop
# uses a constant correction, preserving its existing wrap.
edits={
 13736:[('L',0,.52,0,.12)],13737:[('L',.85,2.67,0,.12)],
 1824:[('R',104.81,104.97,0,.08)],
 1764:[('L',84.72,84.96,.13,.08),('L',86.52,88.64,.18,.15)],
 1797:[('L',96.01,119.66,.055,0)],
 1811:[('R',15.92,18.8,.14,.06)],
 1821:[('R',66.54,73.7,0,0,-.09)],
 1830:[('L',15.55,16.97,.14,.14),('R',162.03,162.17,.12,.05)],
 1842:[('L',100.85,119.48,.08,0),('R',119.33,119.92,.06,0)],
 1917:[('L',58.95,59.08,0,0,.10),('R',58.91,59.12,0,0,.33)],
 1860:[('L',21.14,21.43,.12,.04),('L',85.22,86.1,0,.06),('R',60.06,61.19,0,.07)],
 1865:[('L',42.55,42.89,.09,0)],
 1880:[('L',3.09,3.52,0,.16),('R',3.09,3.52,0,.16),('R',4.88,5.24,.19,.37),
       ('L',13.9,17.43,.23,.40),('R',13.57,17.43,.23,.40),('R',23.15,24.82,.26,.30),
       ('L',63.16,68.13,.23,.40),('R',63.03,68.23,.23,.40),('R',70.12,71.62,.16,.24),
       ('R',75.31,76.23,.16,.32),('R',84.13,84.24,.08,.11)],
 1897:[('L',81.025,81.08,.12,.24)],
 2270:[('R',0,1.34,.11,0)],
 390:[('R',2.98,3.37,.15,0)],
 499:[('L',.86,1.52,0,0,.105)]
}
# Short side contacts checked against the torso mesh in boundary.py.
edges={
 1824:[('L',17.15,17.23,0,0,.10),('L',144.9,144.98,.05,0),('L',203.5,203.58,.05,0)],
 1853:[('L',65.42,65.52,.05,0)],1854:[('L',65.42,65.52,.05,0)],
 1764:[('L',85.18,86.32,0,.05)],
 1798:[('R',33.04,33.12,.05,0),('R',93.04,93.12,.05,0)],
 1807:[('L',37.90,38.04,0,.05)],1811:[('L',31.8,32.98,.04,0)],
 1818:[('R',77.55,80.91,.045,0)],
 1830:[('R',65.40,65.48,.045,0)],
 1917:[('R',99.45,99.54,.045,0)],
 1860:[('L',20.45,20.56,0,.05)],
 1865:[('L',107.58,107.69,.06,0),('L',136.73,136.82,.06,0)]
}
for key,windows in edges.items():edits.setdefault(key,[]).extend(windows)
def shift(i,attr,t):
    y=np.zeros_like(t,dtype=float)
    for side,lo,hi,*delta in edits[i]:
        j=attr-(81 if side=='L' else 90)
        if not 0<=j<len(delta) or not delta[j]:continue
        fade=.32 if i==1880 else .20
        w=np.clip(1-np.maximum(lo-t,t-hi)/fade,0,1)
        y+=w*w*(3-2*w)*delta[j]
    return y

def patch(obj,i):
    result=copy.deepcopy(obj)
    m=result['m_MuscleClip']
    assert not m['m_ValueArrayReferencePose'] and m['m_StartTime']==0
    data=m['m_Clip']['data']
    s=data['m_StreamedClip']
    d=data['m_DenseClip']
    ns=s['curveCount']
    nd=d['m_CurveCount']
    dense=np.asarray(d['m_SampleArray'],float).reshape(d['m_FrameCount'],nd)
    dt=d['m_BeginTime']+np.arange(len(dense))/d['m_SampleRate']
    raw=bytearray(np.asarray(s['data'],dtype='<u4').tobytes())
    tracks={}
    for attr in (81,82,83,90,91,92):
        if not any(shift(i,attr,np.array([(lo+hi)*.5]))[0] for side,lo,hi,*_ in edits[i]):continue
        j=m['m_IndexArray'][attr]
        assert 0<=j<ns+nd
        a,b=shift(i,attr,np.array([0,m['m_StopTime']]))
        assert not m['m_LoopTime'] or a==b
        delta=m['m_ValueArrayDelta'][j]
        delta['m_Start']+=a
        delta['m_Stop']+=b
        if j<ns:tracks[j]=(attr,[])
        else:dense[:,j-ns]+=shift(i,attr,dt)
    if tracks:
        for t,pos,n in frames(raw):
            for k in range(pos,pos+20*n,20):
                j=struct.unpack_from('<i',raw,k)[0]
                if j in tracks:tracks[j][1].append((t,k+4))
        for attr,keys in tracks.values():
            # Add a Hermite delta at existing timestamps. Do not resample
            # original curves or insert keys into the serialized stream.
            times=np.maximum(0,[t for t,k in keys])
            offsets=shift(i,attr,times)
            slope=np.gradient(offsets[1:],times[1:])
            slope=np.r_[0,slope]
            slope[offsets==0]=0
            assert keys[0][0]<0 and keys[1][0]==0
            for n,(t,k) in enumerate(keys):
                x,y,z,v=struct.unpack_from('<4f',raw,k)
                if 0<n<len(keys)-1:
                    h=times[n+1]-times[n]
                    diff=(offsets[n+1]-offsets[n])/h
                    x+=(slope[n]+slope[n+1]-2*diff)/(h*h)
                    y+=(3*diff-2*slope[n]-slope[n+1])/h
                    z+=slope[n]
                struct.pack_into('<4f',raw,k,x,y,z,v+offsets[n])
    s['data']=np.frombuffer(raw,dtype='<u4').tolist()
    d['m_SampleArray']=dense.astype('<f').ravel().tolist()
    return result

def packs():
    for src in ('HypnoWorker','LoveRoom','Missions'):
        for fn,entries in groups(src).items():
            subset={p:(int(c[0]['id'].split(':')[-1]),c) for p,c in entries.items()
                    if c[0]['id'].split(':')[-1] in {str(i) for i in edits}}
            if subset:
                out=fn.with_name('ArmFit.bytes' if src=='Missions' else 'arm_fit_'+fn.name[-1])
                yield src,fn,out,subset

def build():
    matched=set()
    rows=[]
    for src,fn,out,subset in packs():
        source=originals(src)
        env=UnityPy.load(str(fn))
        ab=next(o for o in env.objects if o.type.name=='AssetBundle')
        file=ab.assets_file
        bundle=ab.read_typetree()
        name='gearlab_'+src.lower()+'_'+out.stem.lower()
        cab='CAB-'+uuid.uuid5(uuid.NAMESPACE_URL,'gearlab/'+name).hex
        file.name=cab
        env.file.files={cab:file}
        bundle['m_Name']=bundle['m_AssetBundleName']=name
        entries=dict(bundle['m_Container'])
        bundle['m_Container'],bundle['m_PreloadTable']=[],[]
        keep={ab.path_id}
        for path,(i,clips) in subset.items():
            entry=entries[path]
            assert entry['preloadSize']==1 and not entry['asset']['m_FileID']
            entry['preloadIndex']=len(bundle['m_PreloadTable'])
            bundle['m_Container'].append((path,entry))
            bundle['m_PreloadTable'].append(entry['asset'])
            obj=file.objects[entry['asset']['m_PathID']]
            keep.add(obj.path_id)
            tree=obj.read_typetree()
            assert source.objects[i].read_typetree()==tree
            assert not tree['m_Events'] and not tree['m_ClipBindingConstant']['pptrCurveMapping']
            obj.save_typetree(patch(tree,i))
            matched.add(i)
            rows.append([src,i,tree['m_Name'],fn.name,path,out.relative_to(assets).as_posix(),hashlib.sha256(source.objects[i].get_raw_data()).hexdigest()])
        file.objects={k:v for k,v in file.objects.items() if k in keep}
        ab.save_typetree(bundle)
        payload=env.file.save(packer='original')
        verify=UnityPy.load(payload)
        assert set(verify.container)==set(subset) and len(verify.objects)==len(subset)+1
        out.write_bytes(payload)
        meta=Path(str(out)+'.meta')
        if not meta.exists():
            guid=uuid.uuid5(uuid.NAMESPACE_URL,'gearlab/'+out.relative_to(assets).as_posix()).hex
            importer='TextScriptImporter' if out.suffix=='.bytes' else 'DefaultImporter'
            meta.write_text(f'fileFormatVersion: 2\nguid: {guid}\n{importer}:\n  externalObjects: {{}}\n',encoding='utf8')
        print(src,out.name,len(subset),len(payload),flush=True)
    assert matched==set(edits)
    with (here/'source.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['source','asset','name','original','path','fit','source_sha256'])
        w.writerows(rows)
if __name__=='__main__':
    if sys.argv[1:]!=['--write']:raise SystemExit('Specify --write to bake the selected clips')
    build()
