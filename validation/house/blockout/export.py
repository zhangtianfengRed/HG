"""Export exactly the same metres and hierarchy to GLB and standalone URP prefab."""
from house import *
import json,uuid,struct,re,io
out=A/'KaedeHouse'
meshdir=out/'Meshes'
meshdir.mkdir(exist_ok=True,parents=True)
def guid(p):
    return uuid.uuid5(uuid.NAMESPACE_URL,'manaka/kaede-house/'+p.relative_to(A).as_posix()).hex
def save(p,s):
    p.write_text(s,encoding='utf8',newline='\n')
def meta(p,mode):
    src='fileFormatVersion: 2\nguid: '+guid(p)+'\n'
    if mode=='folder':src+='folderAsset: yes\nDefaultImporter:\n'
    elif mode=='prefab':src+='PrefabImporter:\n'
    else:src+='NativeFormatImporter:\n  mainObjectFileID: '+str(mode)+'\n'
    save(Path(str(p)+'.meta'),src+'  externalObjects: {}\n  userData:\n  assetBundleName:\n  assetBundleVariant:\n')
for p in [out,meshdir]:meta(p,'folder')
# Data lookup: one texel region per swatch, no atlas filtering across surfaces.
texture=out/'KaedePalette.png'
atlas=np.zeros((16,16,3),'u1')
uv={}
for i,(name,col) in enumerate(rgb.items()):
    atlas[i//16,i%16]=list(col)
    uv[name]=((i%16+.5)/16,(i//16+.5)/16)
Image.fromarray(atlas.repeat(8,0).repeat(8,1)).save(texture)
save(out/'KaedePalette.png.meta',f"""fileFormatVersion: 2
guid: {guid(texture)}
TextureImporter:
  internalIDToNameTable: []
  externalObjects: {{}}
  serializedVersion: 13
  mipmaps:
    enableMipMap: 0
    sRGBTexture: 1
  isReadable: 0
  textureSettings:
    serializedVersion: 2
    filterMode: 0
    aniso: 1
    mipBias: 0
    wrapU: 1
    wrapV: 1
    wrapW: 1
  nPOTScale: 0
  textureType: 0
  textureShape: 1
  alphaUsage: 0
  maxTextureSize: 128
  platformSettings:
  - serializedVersion: 3
    buildTarget: DefaultTexturePlatform
    maxTextureSize: 128
    textureFormat: -1
    textureCompression: 0
    overridden: 0
  spriteMode: 0
  userData:
  assetBundleName:
  assetBundleVariant:
""")
mat=out/'Kaede.mat'
material=(A/'GearLabFloor.mat').read_text().replace('GearLabFloor','Kaede').replace('0.23, g: 0.31, b: 0.37','1, g: 1, b: 1').replace('_Smoothness: 0.5','_Smoothness: 0.18')
for key in ['_BaseMap','_MainTex']:
    material=material.replace(key+':\n        m_Texture: {fileID: 0}',key+':\n        m_Texture: {fileID: 2800000, guid: '+guid(texture)+', type: 3}')
assert material.count(guid(texture))==2
save(mat,material);meta(mat,2100000)
layout=(A/'Mesh/AE_House_10_LOD0.asset').read_text()
pre=layout[:layout.index('  m_SubMeshes:')]
middle=layout[layout.index('  m_Shapes:'):layout.index('  m_IndexFormat:')]
tail=layout[layout.index('  m_CompressedMesh:'):layout.index('  m_LocalAABB:')]
def vector(v):
    return '{x: %.8g, y: %.8g, z: %.8g}'%tuple(v)
def native(path,pos,n,uvs,tri):
    X=pos[:,[0,2,1]]
    N=n[:,[0,2,1]]
    tex=uvs.copy();tex[:,1]=1-tex[:,1]
    V=np.column_stack((X,N,tex)).astype('<f4')
    idx=tri[:,[0,2,1]]
    wide=int(len(V)>65535)
    a,b=X.min(0),X.max(0)
    center=vector((a+b)*.5);extent=vector((b-a)*.5)
    src=pre.replace('AE_House_10_LOD0',path.stem)+f"""  m_SubMeshes:
  - serializedVersion: 2
    firstByte: 0
    indexCount: {idx.size}
    topology: 0
    baseVertex: 0
    firstVertex: 0
    vertexCount: {len(V)}
    localAABB:
      m_Center: {center}
      m_Extent: {extent}
"""+middle+f"""  m_IndexFormat: {wide}
  m_IndexBuffer: {idx.astype('<u4' if wide else '<u2').tobytes().hex()}
  m_VertexData:
    serializedVersion: 3
    m_VertexCount: {len(V)}
    m_Channels:
"""
    for ch in range(14):
        offset,dim={0:(0,3),1:(12,3),4:(24,2)}.get(ch,(0,0))
        src+=f'    - stream: 0\n      offset: {offset}\n      format: 0\n      dimension: {dim}\n'
    src+=f'    m_DataSize: {V.nbytes}\n    _typelessdata: '+V.tobytes().hex()+'\n'+tail+f"""  m_LocalAABB:
    m_Center: {center}
    m_Extent: {extent}
  m_MeshUsageFlags: 0
  m_CookingOptions: 30
  m_BakedConvexCollisionMesh:
  m_BakedTriangleCollisionMesh:
  m_MeshMetrics[0]: 1
  m_MeshMetrics[1]: 1
  m_MeshOptimizationFlags: -1
  m_StreamData:
    serializedVersion: 2
    offset: 0
    size: 0
    path:
"""
    save(path,src);meta(path,4300000)
binary=bytearray()
views=[];access=[];meshes=[];nodes=[]
def blob(payload):
    views.append(dict(buffer=0,byteOffset=len(binary),byteLength=len(payload)))
    binary.extend(payload);binary.extend(b'\0'*(-len(binary)%4))
    return len(views)-1
def acc(v,fmt='VEC3',position=False):
    v=v.astype('<u4' if fmt=='SCALAR' else '<f4')
    entry=dict(bufferView=blob(v.tobytes()),componentType=5125 if fmt=='SCALAR' else 5126,count=len(v),type=fmt)
    if position:entry.update(min=v.min(0).tolist(),max=v.max(0).tolist())
    access.append(entry)
    return len(access)-1
def gl(v):return v[..., [0,2,1]]*[1,1,-1]
paths=['','Ground','Upper','Roof','Garden']+list(data)
def parent(k):
    return k.split('/')[0] if '/' in k else ''
def children(k):
    return [i for i,t in enumerate(paths) if i and parent(t)==k]
def pivot(k):return pivots.get(k,np.zeros(3))
def meshpath(k):return meshdir/(k.replace('/','_')+'.asset')
colliders={'Floor','Walls','Windows','Rooms','Stairs','StairGuard','EntryDoor','EntrySteps','Balcony','TerraceSlider','Engawa','Site','Gate','Porch','Interior','Portal','Service'}
def identifier(k):return 100000+paths.index(k)*10
common="""  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {fileID: 0}
  m_PrefabInstance: {fileID: 0}
  m_PrefabAsset: {fileID: 0}
"""
renderer=(A/'GameObject/apartment01.prefab').read_text().split('MeshRenderer:\n')[1].split('--- !u!')[0]
def prefab(k):
    name=k.split('/')[-1] or 'KaedeHouse'
    id=identifier(k);child=children(k)
    count=2 if not child else 0
    collision=name in colliders
    obj=f'--- !u!1 &{id}\nGameObject:\n  serializedVersion: 6\n'+common+'  m_Component:\n'
    for j in range(1,2+count+int(collision)):obj+=f'  - component: {{fileID: {id+j}}}\n'
    obj+=f"""  m_Layer: 0
  m_Name: {name}
  m_TagString: Untagged
  m_Icon: {{fileID: 0}}
  m_NavMeshLayer: 0
  m_StaticEditorFlags: 0
  m_IsActive: 1
--- !u!4 &{id+1}
Transform:
  serializedVersion: 2
"""+common+f"""  m_GameObject: {{fileID: {id}}}
  m_LocalRotation: {{x: 0, y: 0, z: 0, w: 1}}
  m_LocalPosition: {vector(pivot(k)[[0,2,1]])}
  m_LocalScale: {{x: 1, y: 1, z: 1}}
  m_ConstrainProportionsScale: 0
  m_Children:"""
    obj+=('\n'+''.join(f'  - {{fileID: {identifier(paths[i])+1}}}\n' for i in child)) if child else ' []\n'
    obj+=f'  m_Father: {{fileID: {identifier(parent(k))+1 if k else 0}}}\n  m_LocalEulerAnglesHint: {{x: 0, y: 0, z: 0}}\n'
    if child:return obj
    owner=common+f'  m_GameObject: {{fileID: {id}}}\n'
    ref='  m_Mesh: {fileID: 4300000, guid: '+guid(meshpath(k))+', type: 2}\n'
    obj+=f'--- !u!33 &{id+2}\nMeshFilter:\n'+owner+ref
    obj+=f'--- !u!23 &{id+3}\nMeshRenderer:\n'+owner+'  m_Enabled:'+renderer.split('  m_Enabled:',1)[1].split('  m_Materials:')[0]
    obj+='  m_Materials:\n  - {fileID: 2100000, guid: '+guid(mat)+', type: 2}\n  m_StaticBatchInfo:'+renderer.split('  m_StaticBatchInfo:')[1]
    if collision:
        obj+=f'--- !u!64 &{id+4}\nMeshCollider:\n  serializedVersion: 5\n'+owner+"""  m_Material: {fileID: 0}
  m_IncludeLayers:
    serializedVersion: 2
    m_Bits: 0
  m_ExcludeLayers:
    serializedVersion: 2
    m_Bits: 0
  m_LayerOverridePriority: 0
  m_IsTrigger: 0
  m_ProvidesContacts: 0
  m_Enabled: 1
  m_Convex: 0
  m_CookingOptions: 30
"""+ref
    return obj
pref=out/'KaedeHouse.prefab'
save(pref,'%YAML 1.1\n%TAG !u! tag:unity3d.com,2011:\n'+''.join(map(prefab,paths)));meta(pref,'prefab')
stats=[]
for k in paths:
    node={'name':k.split('/')[-1] or 'KaedeHouse'}
    nodes.append(node)
    if children(k):
        node['children']=children(k)
        continue
    node.update(mesh=len(meshes),translation=gl(pivot(k)).tolist())
    points=[];tex=[];idx=[]
    for c,v in data[k]:
        i=len(points)
        idx.append([i,i+1,i+2])
        if len(v)==4:idx.append([i,i+2,i+3])
        points.extend(v);tex.extend([uv[c]]*len(v))
    pos=np.array(points)-pivot(k)
    tri=np.array(idx)
    verts=pos[tri]
    normals=np.cross(verts[:,1]-verts[:,0],verts[:,2]-verts[:,0])
    mag=np.linalg.norm(normals,axis=1)
    assert mag.min()>1e-10,(k,mag.min())
    n=np.zeros_like(pos)
    for j in range(3):n[tri[:,j]]=normals/mag[:,None]
    tex=np.array(tex)
    native(meshpath(k),pos,n,tex,tri)
    attrs=dict(POSITION=acc(gl(pos),position=True),NORMAL=acc(gl(n)),TEXCOORD_0=acc(tex,'VEC2'))
    meshes.append(dict(name=k.replace('/','_'),primitives=[dict(attributes=attrs,indices=acc(tri.ravel(),'SCALAR'),material=0)]))
    stats.append(dict(part=k,asset=meshpath(k).relative_to(A).as_posix(),guid=guid(meshpath(k)),vertices=len(pos),triangles=len(tri),collider=node['name'] in colliders))
img=blob(texture.read_bytes())
gltf=dict(asset=dict(version='2.0',generator='KaedeHouse'),scene=0,scenes=[dict(nodes=[0])],nodes=nodes,meshes=meshes,
    images=[dict(bufferView=img,mimeType='image/png')],samplers=[dict(magFilter=9728,minFilter=9728)],textures=[dict(sampler=0,source=0)],
    materials=[dict(name='Kaede',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=.82))],
    buffers=[dict(byteLength=len(binary))],bufferViews=views,accessors=access)
src=json.dumps(gltf,separators=(',',':')).encode()
src+=b' '*(-len(src)%4)
glb=D/'KaedeHouse.glb'
glb.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(src)+len(binary),len(src),b'JSON')+src+struct.pack('<I4s',len(binary),b'BIN\0')+binary)
save(D/'manifest.json',json.dumps(dict(name='KaedeHouse',units='metres',source='house.py',prefab='Assets/KaedeHouse/KaedeHouse.prefab',palette='KaedePalette.png',size=[128,128],material='Kaede.mat',meshes=stats),indent=2))
print(glb.stat().st_size,'bytes',len(stats),'meshes',sum(x['triangles'] for x in stats),'triangles')
