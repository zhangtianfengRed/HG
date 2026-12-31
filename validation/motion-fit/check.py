"""Independent readback of baked contacts, state channels, and rear-view motion samples."""
from table import *
from collections import Counter,defaultdict
import tree_sitter as ts, tree_sitter_c_sharp as cs
import zlib
from batch import inventory,restricted_faces

def check_code():
    parser=ts.Parser(ts.Language(cs.language()))
    for p in [A/'Restored/SourceWardrobeBake.cs',A/'Editor/GearMeshImporter.cs']:
        assert not parser.parse(p.read_bytes()).root_node.has_error
    code=(A/'Restored/SourceWardrobeBake.cs').read_text(encoding='utf-8')
    assert code.startswith('#if UNITY_EDITOR') and 'r.local && spec==null && !r.hair' in code
    assert 'depends(table)' in code and 'vertices[id].Equals(expected)' in code
    assert 'if(axis==1)continue' in code and 'contact?.figure[axis]' in code
    assert code.index('owner.AddStateShapes(key,mesh)')<code.index('ReadContacts(path,mesh,depends)')<code.index('else BakeFigure(mesh,null,contact)')
    src=(A/'Restored/SourceWardrobeFigure.cs').read_text(encoding='utf-8')
    assert 'restScale*(1f+.085f*dimensions[1])' in src and 'FitFigure(o)' in src
    assert 'if(figure.previewFigure)figure.FitFigure(obj)' in (A/'Restored/SourceWardrobe.cs').read_text(encoding='utf-8')
    assert table.read_bytes()==build()

def shorts(path,weights,shapes):
    r=read(A.parent/path)
    x,i,b,tri=load(r);f=figure(x)
    ii=i.copy();bb=b.copy();ff=f.copy()
    for j,(ind,wt) in weights.items():ii[j]=ind;bb[j]=wt
    for (j,k),d in shapes.items():ff[j,k]=d
    # The original atlas contains transparent space. Test its actual garment UVs.
    p=r['part']
    with open(S/'Roxanne/meshes.rxb','rb') as raw:
        raw.seek(p['offset'])
        _,uv,_,_,tr=body.readmesh(raw.read(p['length']),dict(p,offset=0))
    assert np.array_equal(tr,tri)
    image=read(A/'GearBake/Images/Roxanne/sharedassets1~assets@1066.geartex')
    info=image['info']
    with open(A.parent/image['file'],'rb') as raw:
        raw.seek(info['offset'])
        rgba=np.frombuffer(zlib.decompress(raw.read(info['length']),-15),'u1').reshape(info['height'],info['width'],4)
    assert info['format']==4
    coords=np.vstack([uv,sample(np.c_[uv,np.zeros(len(uv))],tri)[:,:2]])
    u,y=(coords*np.array([info['width'],info['height']])).astype(int).T
    assert np.all(rgba[y,u,3]==255)
    catalog=read(S/'Roxanne/catalog.json')
    entry=next(a for a in catalog['items'] if a['key']=='Skirt0')
    for key in set([p['mats'][0]]+[v['changes'][0]['mat'] for v in entry['variants']]):
        look=read(A/'Resources/GearLooks/Roxanne'/(key.replace(':','@').replace('.','~')+'.gearlook'))
        assert look['surface']['baseTex']==info['id'] and look['surface']['uv']==[1,1,0,0]
    print('Gym_Short atlas fully opaque at',len(coords),'vertex/face/edge samples, variants',len(entry['variants']))
    # Replay the original lower-garment tracks in bind space. No animation,
    # opening or hem should be replaced with a correction for a worn state.
    states=read(S/'Roxanne/Appearance/states.json')
    assert any(q['key']=='node452427' and q['regular']=='Skirt0' for q in states['pairs'])
    tracks=defaultdict(list)
    with open(S/'Roxanne/Appearance/states.rxb','rb') as raw:
        for c in states['controls']:
            if c['part']!=p['id']:continue
            assert c['weights']==[100.]
            raw.seek(c['offset']);shift=np.fromfile(raw,'<f4',3*len(x)).reshape(-1,3)
            for clip in c['clips']:tracks[clip['id']].append((shift,clip['values']))
    frames=0;mincos=1.;minratio=1.
    # The two channels act together. Measure the travel of the worn-to-lowered
    # vertices after both old and new skinning in left/right crossing steps.
    moving=np.array(sorted(weights))
    transforms=[pose(sign,30,15,3) for sign in (-1,1)]
    def step(delta,index,weight,mat):
        p=x[moving]
        return skin(p+delta[moving],index[moving],weight[moving],mat)-skin(p,index[moving],weight[moving],mat)
    for clips in tracks.values():
        for k in range(len(clips[0][1])):
            state=x+sum(shift*(vals[k]/100.) for shift,vals in clips)
            assert np.isfinite(state).all()
            for mat in transforms:
                old=step(state-x,i,b,mat);new=step(state-x,ii,bb,mat)
                use=np.linalg.norm(old,axis=1)>.01
                if not use.any():continue
                mincos=min(mincos,float(dot(unit(old[use]),unit(new[use])).min()))
                minratio=min(minratio,float((np.linalg.norm(new[use],axis=1)/np.linalg.norm(old[use],axis=1)).min()))
            frames+=1
    print('Original lower-garment tracks:',len(tracks),'frames',frames,'minimum movement cosine and length ratio:',round(mincos,4),round(minratio,4))
    assert mincos>.97 and minratio>.95
    # Use a fixed rear direction instead of the fitted triangle normals.
    # Exclude the inner leg strip where the other thigh can occlude the first.
    ref=sample(x,tri)
    keep=(ref[:,1]>.032)&(abs(ref[:,0])>.026)&(abs(ref[:,0])<.128)&(ref[:,2]<.80)
    def rear(scene,cloud):
        select=sample(cloud,tri)[keep]
        ray=np.zeros_like(select);ray[:,1]=1
        hit=scene.scene.run((select+.16*ray).astype('f'),(-ray).astype('f'),output=1)
        # On crossing steps the far trouser leg can be hidden by the opposite
        # thigh. Identify the hit by its original triangle, not posed world X.
        side=v[t[hit['primID']],0].mean(1)
        visible=(hit['primID']>=0)&(side*ref[keep,0]>0)
        return np.where(visible,hit['tfar']-.16,np.nan)
    base=rear(Scene(np.zeros(8),{}),x)
    valid=(base>.0001)&(base<.025)
    rng=np.random.default_rng(3012)
    results=[];tested=0
    for k in range(256):
        sign=(-1)**k
        params=rng.uniform(-1,1,8)
        if k<4:params[:]=(-1)**(k//2)
        mat=pose(sign,rng.uniform(8,30),rng.uniform(5,24),3)
        for j in (73,75):mat[j]=rot(j,rng.uniform(-18,18),k%3)
        scene=Scene(params,mat)
        pair=[]
        distances=[rear(scene,scene.transform(x,idx,wt,fig)) for idx,wt,fig in [(i,b,f),(ii,bb,ff)]]
        shared=valid&np.isfinite(distances).all(0)
        tested+=shared.sum()
        for depth in distances:
            d=depth[shared]*(1+.085*params[1])
            pair.extend([int((d<-.00025).sum()),int((d<-.0015).sum()),float(max(0,-d.min()*1000))])
        results.append(pair)
    with open(D/'rear.csv','w',newline='') as out:
        writer=csv.writer(out);writer.writerow('old025 old15 maxOldMM new025 new15 maxNewMM'.split());writer.writerows(results)
    result=np.array(results)
    print('Independent rear rays',tested,'in',len(results),'additional mixed poses. Old/new >0.25mm and >1.5mm:',result[:,[0,1,3,4]].sum(0).astype(int))
    print('Unpaired rear rays (occluded or no hit):',len(results)*valid.sum()-tested)
    print('Peak rear depth mm old/new:',result[:,[2,5]].max(0).round(3),'poses with higher severe count:',int((result[:,4]>result[:,1]).sum()))
    assert result[:,4].sum()<result[:,1].sum() and result[:,3].sum()<result[:,0].sum()
    assert result[:,5].max()<result[:,2].max()

def main():
    check_code()
    selected={r['path']:r for r in rows() if r['status']=='pass'}
    wanted,materials,states=inventory()
    assert set(wanted)=={r['path'] for r in rows()}
    tally=Counter();axes=Counter();summary=defaultdict(lambda:np.zeros(6))
    for path,weights,shapes,pins in decode():
        row=selected.pop(path)
        r=read(A.parent/path);x,i,b,tri=load(r)
        assert path not in states and not r.get('tracks') and r.get('local') and not r['floor']
        restrict=restricted_faces(r,materials[path])
        assert restrict is not True
        ix,border,_=topology(x,tri)
        changed=list(set(weights)|{j for j,k in shapes}|pins)
        assert not border[changed].any()
        if restrict is not None:assert not np.isin(ix[tri[restrict]],ix[changed]).any()
        if r['part']['id']=='r452527':shorts(path,weights,shapes)
        axes.update(k for j,k in shapes)
        tally.update(weights=len(weights),channels=len(shapes),pins=len(pins))
        file=D/'results'/(row['source']+'-'+Path(path).stem+'.csv')
        data=list(csv.reader(file.open()))[1:]
        stats=np.array([line[1:] for line in data],float)
        assert improves(stats[:,:3],stats[:,3:])
        for label,*values in data:summary[re.match('[a-z]+',label)[0]]+=np.array(values,float)
    assert not selected
    print('Candidates',len(rows()),Counter(r['status'] for r in rows()))
    print('Installed by catalog',Counter(r['source'] for r in rows() if r['status']=='pass'))
    print('Sparse records',tally,'figure records by axis',axes)
    for key,values in summary.items():print(key,'old/new >0.25mm and >1.5mm:',values[[0,1,3,4]].astype(int))
    print('Totals',sum(summary.values())[[0,1,3,4]].astype(int))
    print('Checks passed. Static pose estimates, no Unity execution.')
if __name__=='__main__':main()

