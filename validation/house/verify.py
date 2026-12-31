"""Static mesh roundtrip, prefab references and clearance probe, no engine."""
from pathlib import Path
import re, json, yaml, numpy as np, trimesh
from embreex import rtcore_scene as rc
from embreex.mesh_construction import TriangleMesh
D=Path(__file__).resolve().parent
A=D.parents[1]/'recreation/Recovered/Assets'
root=A/'KaedeHouse'
rows=json.loads((D/'manifest.json').read_text())['meshes']
def guid(path):return yaml.safe_load(Path(str(path)+'.meta').read_text())['guid']
pref=(root/'KaedeHouse.prefab').read_text().split('--- !u!')[1:]
objs={}
for section in pref:
    header,doc=section.split('\n',1)
    key=int(header.split('&')[1])
    assert key not in objs
    objs[key]=yaml.safe_load(doc)
transforms={}
lookup={guid(p):p for p in root.rglob('*') if p.is_file() and p.suffix!='.meta'}
assert len(lookup)==len(rows)+7
for key,info in objs.items():
    kind,obj=next(iter(info.items()))
    if kind=='GameObject':
        for ref in obj['m_Component']:
            component=objs[ref['component']['fileID']]
            assert next(iter(component.values()))['m_GameObject']['fileID']==key
    elif kind=='Transform':
        for ref in obj['m_Children']:assert objs[ref['fileID']]['Transform']['m_Father']['fileID']==key
    elif kind=='MeshRenderer':
        material=lookup[obj['m_Materials'][0]['guid']].read_text()
        assert any(guid(root/t) in material for t in ('KaedePalette.png','Furniture.png')) and '933532a4fcc9baf4fa0491de14d08ed7' in material
        if 'm_Name: Kaede\n' in material:assert guid(root/'InteriorLight.png') in material and '_EMISSION' in material
    elif kind in ('MeshCollider','MeshFilter'):
        meshid=obj['m_Mesh']['guid']
        assert meshid in lookup
        if kind=='MeshFilter':
            pos=objs[key-1]['Transform']['m_LocalPosition']
            transforms[meshid]=[pos['x'],pos['y'],pos['z']]
assert sum('MeshCollider' in o for o in objs.values())==sum(r['collider'] for r in rows)
print(len(objs),'objects/components;',len(transforms),'filters;',sum(r['collider'] for r in rows),'colliders. Prefab refs OK.')
scene=trimesh.load_scene(D/'KaedeHouse.glb',process=False)
assert len(scene.geometry)==len(rows)
triangles=[]
for row in rows:
    mid=row['guid']
    f=A/row['asset']
    assert guid(f)==mid
    content=f.read_text()
    def field(name):return content.split(name+': ',1)[1].split('\n',1)[0]
    V=np.frombuffer(bytes.fromhex(field('_typelessdata')),'<f4').reshape(-1,8)
    I=np.frombuffer(bytes.fromhex(field('m_IndexBuffer')),'<u4' if int(field('m_IndexFormat')) else '<u2').reshape(-1,3)
    assert len(V)==int(field('m_VertexCount'))==row['vertices'] and I.max()<len(V)
    assert len(I)==row['triangles'] and np.isfinite(V).all()
    assert np.allclose(np.linalg.norm(V[:,3:6],axis=1),1,atol=1e-5)
    assert np.all((V[:,6:8]>=0)&(V[:,6:8]<=1))
    node=next(n for n in scene.graph.nodes_geometry if scene.graph[n][1]==f.stem)
    mat,g=scene.graph[node]
    mesh=scene.geometry[g]
    assert mesh.visual.material.baseColorTexture.size in [(4096,4096),(2048,2048)]
    assert np.allclose(mat[:3,3]*[1,1,-1],transforms[mid])
    assert np.array_equal(mesh.faces[:,[0,2,1]],I)
    assert np.allclose(mesh.vertices*[1,1,-1],V[:,:3])
    assert np.allclose(mesh.visual.uv,V[:,6:8],atol=1e-6)
    if row['collider'] and row['part']!='Ground/EntryDoor':
        triangles.append((V[:,:3]+transforms[mid])[I])
print(sum(r['triangles'] for r in rows),'triangles. GLB and Unity geometry, UVs, bounds of indices, texture size and transforms OK.')
T=np.concatenate(triangles).astype('f')
scene=rc.EmbreeScene()
tm=TriangleMesh(scene,T.reshape(-1,3),np.arange(T.size//3,dtype='i').reshape(-1,3))
def cast(p,v):
    return scene.run(np.array(p,'f'),np.tile(v,(len(p),1)).astype('f'),output=1)['tfar']
# Vertical rays through the clear centre of open doorways and walking line. Not a character controller test.
treads=np.array([[.5,.45+(j+1)*2.9/16,2.125+j*.25] for j in range(16)])
assert np.allclose(cast(treads+[0,.10,0],[0,-1,0]),.10,atol=.001)
ceiling=cast(treads+[0,.01,0],[0,1,0])+.01
assert min(ceiling)>2.0
print('16 treads; minimum vertical clearance sampled at centres %.3fm'%min(ceiling))
samples=[]
def path(points):
    for a,b in zip(points,points[1:]):
        samples.extend(np.linspace(a,b,45))
path([(-.49,.31,-1.47),(-.49,.31,1.30),(-.49,.46,1.68),(.501,.46,1.68),(.501,.46,1.95)])
path([(-.537,.46,1.87),(-.537,.46,5.4),(-.39,.46,6.5),(1.74,.46,6.5),(1.74,.46,5.92),(2.697,.46,5.92),(2.697,.46,5.16)])
path([(-.537,.46,3.12),(-3.49,.46,3.12)])
path([(-.537,.46,1.72),(-.537,.46,1.07),(1.527,.53,1.07)])
path([(.45,3.36,6.21),(.45,3.36,6.55),(1.762,3.36,6.55),(-.52,3.36,6.55),(-.52,3.36,1.20),(1.692,3.36,1.20)])
path([(-.52,3.36,2.67),(-1.391,3.36,2.67)])
path([(-.52,3.36,4.71),(-1.64,3.36,4.71)])
P=np.array(samples)
P[(P[:,1]<.46)&(P[:,2]>=1.432),1]=.46  # genkan step
heights=cast(P+[0,.06,0],[0,1,0])+.06
assert heights.min()>1.88,(P[heights.argmin()],heights.min())
print(len(P),'centreline headroom samples OK, entry leaf excluded. Static only.')
