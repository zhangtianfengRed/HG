"""Read the shipped GearLab meshes, independent of space.Layout's placement math."""
from pathlib import Path
from collections import Counter
import sys
import numpy as np
import yaml
from embreex import rtcore_scene as rc
from embreex.mesh_construction import TriangleMesh

here=Path(__file__).resolve().parent
source=here.parent/'house'
sys.path[:0]=[str(source),str(source/'deps'),str(source/'gearlab')]
import house,sliders
from interiors import curtains,tassels

G=sliders.G
objects={}
for block in (G/'GearLabHouse.prefab').read_text(encoding='utf8').split('--- !u!')[1:]:
    header,doc=block.split('\n',1)
    objects[int(header.split('&')[1])]=yaml.load(doc,Loader=yaml.CSafeLoader)
transforms={v['MeshFilter']['m_Mesh']['guid']:objects[i-1]['Transform']
            for i,v in objects.items() if 'MeshFilter' in v}
vertices={};triangles={};starts={};indices={}
for path in (G/'InteriorMeshes').glob('*.asset'):
    k=path.stem.replace('_','/',1)
    tr=transforms[sliders.guid(path)]
    assert list(tr['m_LocalRotation'].values())==[0,0,0,1]
    assert list(tr['m_LocalScale'].values())==[1,1,1]
    mesh=yaml.load(path.read_text().split('&4300000\n',1)[1],Loader=yaml.CSafeLoader)['Mesh']
    v=np.frombuffer(bytes.fromhex(mesh['m_VertexData']['_typelessdata']),'<f4').reshape(-1,8)
    idx=np.frombuffer(bytes.fromhex(mesh['m_IndexBuffer']),'<u4' if mesh['m_IndexFormat'] else '<u2').reshape(-1,3)
    assert np.isfinite(v).all() and idx.max()<len(v)
    p=(v[:,:3]+sliders.xyz(tr['m_LocalPosition']))[:,[0,2,1]]
    vertices[k]=p
    indices[k]=idx
    triangles[k]=p[idx]
    if k in house.fixtures:
        starts[k]=np.cumsum([0]+[len(q) for c,q in house.data[k]])
        assert starts[k][-1]==len(v)
        assert np.allclose(np.linalg.norm(v[:,3:6],axis=1),1,atol=.0001)
assert len(triangles)==44

def points(k,span):
    return vertices[k][starts[k][span.start]:starts[k][span.stop]]

def bounds(p):
    return np.array([p.min(0),p.max(0)])

def overlaps(a,b):
    return np.all(np.minimum(a[1],b[1])-np.maximum(a[0],b[0])>1e-5)

# Linear tracks mean the union of the endpoint boxes covers every intermediate pose.
sweeps=[];portals={}
for i,(a,b) in enumerate(zip(sliders.parts(0),sliders.parts(1))):
    if i%3:
        sweeps.append(bounds(np.vstack((a,b))[:,:,[0,2,1]].reshape(-1,3)))
for comp,origin,rot,_ in sliders.decode():
    extent=np.abs(rot)@np.array([comp['width']/2+.118,1.065,.25])
    center=origin+[0,1.065,0]
    portals[comp['label']]=np.array([center-extent,center+extent])[:,[0,2,1]]
assert len(portals)==9 and len(sweeps)==18

walls=np.concatenate([t for k,t in triangles.items() if k.endswith(('/Rooms','/Walls'))])
def support(item,k):
    if item.name=='coffee cup':return triangles['Ground/CoffeeTable']
    if item.name in ('dining cup','chopstick'):return triangles['Ground/Dining']
    if item.edge=='z-':
        # Never count the underside of the tested object as its own support.
        a,b=starts[k][item.span.start],starts[k][item.span.stop]
        t=triangles[k][((indices[k]<a)|(indices[k]>=b)).all(1)]
        return t[np.ptp(t[:,:,2],axis=1)<1e-5]
    return walls

def probe(t,samples,direction):
    scene=rc.EmbreeScene()
    mesh=TriangleMesh(scene,t.reshape(-1,3).astype('f'),np.arange(t.size//3,dtype='i').reshape(-1,3))
    distance=scene.run((samples-.01*direction).astype('f'),
                       np.tile(direction,(len(samples),1)).astype('f'),output=1)['tfar']
    return abs(distance-.01).max()

counts=Counter()
for k,items in house.fixtures.items():
    for item in items:
        p=points(k,item.span)
        box=bounds(p)
        axis='xyz'.index(item.edge[0])
        side=int(item.edge[1]=='+')
        direction=np.eye(3)[axis]*(2*side-1)
        face=p[abs(p[:,axis]-box[side,axis])<1e-5]
        lo,hi=bounds(face)
        # Probe the perimeter and interior, including the corners beside jambs.
        uv=np.mgrid[.001:.999:13j,.001:.999:13j].reshape(2,-1).T
        samples=lo+np.insert(uv,axis,0,axis=1)*(hi-lo)
        err=probe(support(item,k),samples,direction)
        assert err<.0005,(k,item.name,box,err)
        assert not any(overlaps(box,b) for b in sweeps),(k,item.name)
        for room,b in portals.items():
            assert not overlaps(box,b),(room,k,item.name,box)
        if item.name=='picture':
            print(k,'picture',np.round(box.mean(0),3),'max support error %.4f mm'%(err*1000))
            if item.center and k=='Upper/BedroomDecor':
                print('次卧 clearance from outer jamb %.4f m'%(box[0,1]-portals['次卧'][1,1]))
        counts[item.name]+=1
for k,groups in tassels.items():
    for tie,span in groups:
        p=points(k,span)
        top=p[p[:,2]==p[:,2].max()].mean(0)
        edge=points(k,slice(tie,tie+1))[[0,3]].mean(0)
        assert np.linalg.norm(top-edge)<.0001
assert sum(map(len,tassels.values()))==16
print('16 tassel cords seated on curtain tiebacks')
for k,groups in curtains.items():
    for span,right,floor in groups:
        b=bounds(points(k,span))
        assert not any(overlaps(b,d) for d in sweeps+list(portals.values()))
        if floor is not None:assert b[0,2]>=floor+.02
        if right is not None:
            wall=triangles[k.split('/')[0]+'/Rooms']
            ends=wall[:,:,0].mean(1)
            vertical=wall[(ends<0)&(np.ptp(wall[:,:,0],axis=1)<1e-5)&(np.ptp(wall[:,:,2],axis=1)>2.5)]
            plane=vertical[:,:,0].mean(1)
            assert b[1,0]+.035<plane[plane>-2].min()
for k,t in triangles.items():
    if k.split('/')[-1] not in ('Interior','Joinery','Washitsu','Bedding','LivingDecor',
                                'HallDecor','BedroomDecor') and k not in house.furniture:continue
    # Include even untagged props. Leave the first 10 cm for floor finishes and skirting.
    lo,hi=t.min(1),t.max(1)
    for room,b in portals.items():
        hits=(hi[:,2]>b[0,2]+.10)&np.all((hi>=b[0])&(lo<=b[1]),axis=1)
        assert not hits.any(),(k,room,hits.sum())
assert counts['picture']==10 and counts['curtain bracket']==16
print(sum(counts.values()),'assemblies, 169 support samples each',dict(counts))
print('All clear of 9 portal envelopes and 18 swept leaf boxes. Static only.')
if '--preview' in sys.argv:
    from gearlab.paint import preview
    preview.doorViews.update(doorway=(-1.70,3.73,8.08,90),stairwell=(1.23,1.62,5.50,99))
    for name in ('doorway','doorway-open','stairwell'):
        preview.render(name,720,here/(name+'.png'))
