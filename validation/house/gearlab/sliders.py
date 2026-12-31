"""Decode the actual leaf, frame and collision references from the GearLab prefab."""
from pathlib import Path
import yaml,numpy as np,re
from functools import lru_cache
from embreex import rtcore_scene as rc
from embreex.mesh_construction import TriangleMesh
G=Path(__file__).resolve().parents[2].parent/'recreation/Recovered/Assets/ManakaRendering'
def guid(p):return re.search('guid: (\\w+)',Path(str(p)+'.meta').read_text())[1]
def xyz(v):return np.array([v[k] for k in 'xyz'],float)
@lru_cache(None)
def decode():
    doc={}
    for block in (G/'GearLabHouse.prefab').read_text(encoding='utf-8').split('--- !u!')[1:]:
        h,d=block.split('\n',1);n=int(h.split('&')[1])
        assert n not in doc
        doc[n]=next(iter(yaml.load(d,Loader=yaml.CSafeLoader).values()))
    assets={guid(p):p for p in (G/'DoorMeshes').glob('*.asset')}
    assert len(assets)==27
    result=[]
    script=guid(G/'GearSlidingDoor.cs')
    for n,comp in doc.items():
        if comp.get('m_Script',{}).get('guid')!=script:continue
        tr=doc[n-1];origin=xyz(tr['m_LocalPosition'])
        assert tr['m_Father']['fileID']==100001 and '引戸' in doc[n-2]['m_Name']
        matrix=np.eye(3) if tr['m_LocalRotation']['y']==0 else np.array([[0,0,-1],[0,1,0],[1,0,0]])
        ids=[x['fileID'] for x in tr['m_Children']]
        assert ids[1:]==[comp['first']['fileID'],comp['second']['fileID']]
        elements=[]
        for j,key in enumerate(ids):
            obj=doc[key]
            assert obj['m_Father']['fileID']==n-1
            mesh=doc[key+1]['m_Mesh'];p=assets.pop(mesh['guid'])
            assert doc[key+2]['m_Materials'][0]['guid']==guid(G/'GearLabWalls.mat')
            text=p.read_text()
            def field(name):return text.split(name+': ',1)[1].splitlines()[0]
            v=np.frombuffer(bytes.fromhex(field('_typelessdata')),'<f4').reshape(-1,8)
            index=np.frombuffer(bytes.fromhex(field('m_IndexBuffer')),'<u2').reshape(-1,3)
            assert len(v)==int(field('m_VertexCount')) and index.size==int(field('indexCount')) and index.max()<len(v)
            t=v[index].copy()
            assert np.all((np.cross(t[:,1,:3]-t[:,0,:3],t[:,2,:3]-t[:,0,:3])*t[:,0,3:6]).sum(1)>0)
            col=doc[obj['m_Children'][0]['fileID']+1]
            assert doc[col['m_GameObject']['fileID']]['m_Layer']==2 and col['m_IncludeLayers']['m_Bits']==64 and col['m_Enabled'] and not col['m_IsTrigger']
            offset=xyz(obj['m_LocalPosition'])
            if j:
                assert np.allclose(xyz(col['m_Size']),np.ptp(v[:,:3],axis=0))
                assert np.allclose(xyz(col['m_Center']),(v[:,:3].min(0)+v[:,:3].max(0))/2)
                assert abs(comp['pocket'])-col['m_Size']['x']/2>comp['width']/2
            else:assert col['m_Mesh']==mesh
            elements.append((t,offset))
        result.append((comp,origin,matrix,elements))
    assert not assets and len(result)==9
    return result

def parts(amount=0):
    for c,origin,rot,elements in decode():
        for j,(tri,home) in enumerate(elements):
            pos=home.copy()
            if j:pos[0]+=amount*(c['pocket']-home[0])
            out=tri.copy()
            out[:,:,:3]=(tri[:,:,:3]+pos)@rot.T+origin
            out[:,:,3:6]=tri[:,:,3:6]@rot.T
            yield out

def check(base,closed):
    scene=rc.EmbreeScene()
    triangles=np.concatenate([base]+[p[:,:,:3] for p in parts(1)]).astype('f')
    mesh=TriangleMesh(scene,triangles.reshape(-1,3),np.arange(triangles.size//3,dtype='i').reshape(-1,3))
    def test(s,pts,v):
        return s.run(np.array(pts,'f'),np.tile(v,(len(pts),1)).astype('f'),output=1)['tfar']
    behavior=(G/'GearSlidingDoor.cs').read_text(encoding='utf8')
    assert 'progress>0 && Occupied(feet)' in behavior and 'CanToggle(Vector3 feet)=>!opened || !Occupied(feet)' in behavior
    assert 'if(!CanToggle(feet))return false;' in behavior
    assert 'dt/.56f' in behavior and 'Time.deltaTime' in (G.parent/'Restored/GearLabActions.cs').read_text(encoding='utf8')
    for c,o,r,items in decode():
        # Check overlaps at closure and distinct rail depths throughout travel.
        left,right=items[1],items[2]
        assert left[0][:,:,2].max()+left[1][2]<right[0][:,:,2].min()+right[1][2]
        for fps in [24,30,60,120]:
            last=0
            for t in np.minimum(1,np.arange(0,1+.56*fps)/(.56*fps)):
                amount=t*t*(3-2*t)
                edges=[]
                for tri,pos in [left,right]:
                    x=pos[0]+amount*(c['pocket']-pos[0])
                    edges.append((x+tri[:,:,0].min(),x+tri[:,:,0].max()))
                assert edges[0][1]>edges[1][0]
                gap=c['width']/2+(edges[0][0] if c['pocket']>0 else -edges[1][1])
                gap=min(c['width'],gap)
                assert gap>=last-.00001
                last=gap
            assert abs(last-c['width'])<1e-5
        along,up,across=r.T
        # A cylinder 42 cm wide must pass through a doorway at human height.
        clear=[]
        for x in np.linspace(-c['width']/2+.25,c['width']/2-.25,13):
            grid=np.array([o+along*(x+a)+up*y-across*.57 for y in np.linspace(.1,1.76,16) for a in np.linspace(-.21,.21,7)])
            if min(test(scene,grid,across))<1.14:continue
            feet=np.array([o+along*x+across*b+up*.25 for b in np.linspace(-.57,.57,14)])
            if max(abs(test(scene,feet,-up)-.25))>.115:continue
            eyes=feet[[0,-1]]+up*.75
            hits=[test(closed,[s],d)[0] for s,d in zip(eyes,(across,-across))]
            if not all(.49<d<.65 for d in hits):continue
            clear.append(x)
        print(c['label'],'width %.3fm'%c['width'],'clear crossings',len(clear),flush=True)
        assert clear,c['label']
