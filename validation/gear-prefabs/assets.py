"""Generate source prefabs with stable identifiers. Never loads the game or Unity."""
from pathlib import Path
import json, uuid, re, math, struct
work=Path(__file__).resolve().parent
A=work.parents[1]/'recreation/Recovered/Assets'
R=A/'Resources'
G=A/'ManakaRendering'
head='%YAML 1.1\n%TAG !u! tag:unity3d.com,2011:\n'
def uid(p):return uuid.uuid5(uuid.NAMESPACE_URL,'Manaka/gear/'+p.relative_to(A).as_posix()).hex
def guid(p):return re.search(r'guid: (\w+)',Path(str(p)+'.meta').read_text())[1]
def write(path,body):
    if not path.exists() or path.read_bytes()!=body.encode():path.write_bytes(body.encode())
def folder(p):
    if p.exists():return
    folder(p.parent);p.mkdir()
    write(Path(str(p)+'.meta'),f'fileFormatVersion: 2\nguid: {uid(p)}\nfolderAsset: yes\nDefaultImporter:\n  externalObjects: {{}}\n')
def save(p,s,kind='PrefabImporter'):
    folder(p.parent)
    write(p,s)
    if isinstance(kind,int):kind=f'NativeFormatImporter:\n  mainObjectFileID: {kind}'
    else:kind+=':'
    meta=Path(str(p)+'.meta')
    if not meta.exists():write(meta,f'fileFormatVersion: 2\nguid: {uid(p)}\n{kind}\n  externalObjects: {{}}\n')
def ref(p,file=2100000,t=2):return f'{{fileID: {file}, guid: {guid(p)}, type: {t}}}'
def obj(kind,num,name,go=None):
    s=f'--- !u!{kind} &{num}\n{name}:\n  m_ObjectHideFlags: 0\n  m_CorrespondingSourceObject: {{fileID: 0}}\n  m_PrefabInstance: {{fileID: 0}}\n  m_PrefabAsset: {{fileID: 0}}\n'
    return s+(f'  m_GameObject: {{fileID: {go}}}\n' if go else '')
def node(n,name,parent,children,components,layer=30,pos='{x: 0, y: 0, z: 0}',rot='{x: 0, y: 0, z: 0, w: 1}',active=1):
    s=obj(1,n,'GameObject').replace('GameObject:\n','GameObject:\n  serializedVersion: 6\n')+'  m_Component:\n'
    s+=''.join(f'  - component: {{fileID: {i}}}\n' for i in [n+1]+components)
    s+=f'  m_Layer: {layer}\n  m_Name: {json.dumps(name,ensure_ascii=False)}\n  m_TagString: Untagged\n  m_IsActive: {active}\n'
    s+=obj(4,n+1,'Transform',n).replace('Transform:\n','Transform:\n  serializedVersion: 2\n')
    s+=f'  m_LocalRotation: {rot}\n  m_LocalPosition: {pos}\n  m_LocalScale: {{x: 1, y: 1, z: 1}}\n'
    s+='  m_Children:' + ('\n'+''.join(f'  - {{fileID: {c+1}}}\n' for c in children) if children else ' []\n')
    return s+f'  m_Father: {{fileID: {parent+1 if parent else 0}}}\n  m_LocalEulerAnglesHint: {{x: 0, y: 0, z: 0}}\n'
def renderer(n,mats,mesh=None,skinned=False,cast=0):
    s='' if skinned else obj(33,n+2,'MeshFilter',n)+f'  m_Mesh: {mesh or "{fileID: 0}"}\n'
    s+=obj(137 if skinned else 23,n+3,'SkinnedMeshRenderer' if skinned else 'MeshRenderer',n)
    s+=f'''  m_Enabled: 1
  m_CastShadows: {cast}
  m_ReceiveShadows: 1
  m_DynamicOccludee: 0
  m_MotionVectors: 1
  m_LightProbeUsage: {cast}
  m_ReflectionProbeUsage: {cast}
  m_RenderingLayerMask: 1
  m_Materials:
'''
    s+=''.join('  - '+v+'\n' for v in mats)
    if skinned:
        s+='''  serializedVersion: 2
  m_Quality: 0
  m_UpdateWhenOffscreen: 1
  m_SkinnedMotionVectors: 1
  m_Mesh: {fileID: 0}
  m_Bones: []
  m_BlendShapeWeights: []
  m_RootBone: {fileID: 0}
  m_AABB:
    m_Center: {x: 0, y: 1, z: 0}
    m_Extent: {x: 2, y: 2, z: 2}
  m_DirtyAABB: 0
'''
    return s
def mat(name,shader,texture=None,furniture=False):
    path=G/(name+'.mat')
    slot=' []\n' if not texture else f'''
    - _BaseMap:
        m_Texture: {ref(texture,2800000,3)}
        m_Scale: {{x: 1, y: 1}}
        m_Offset: {{x: 0, y: 0}}
'''
    save(path,head+f'''--- !u!21 &2100000
Material:
  serializedVersion: 8
  m_ObjectHideFlags: 0
  m_Name: {name}
  m_Shader: {ref(R/'shaders'/(shader+'.shader'),4800000,3)}
  m_Parent: {{fileID: 0}}
  m_ValidKeywords: []
  m_InvalidKeywords: []
  m_LightmapFlags: 4
  m_CustomRenderQueue: -1
  stringTagMap: {{}}
  disabledShaderPasses: []
  m_SavedProperties:
    serializedVersion: 3
    m_TexEnvs:{slot}    m_Ints: []
    m_Floats:
    - _Furnishing: {int(furniture)}
    m_Colors: []
''',2100000)
    return ref(path)
def residence():
    import yaml,sys
    sys.path.insert(0,str(work.parent/'house'))
    from space import Layout,contact
    layout=Layout()
    house=A/'KaedeHouse'
    paint=mat('GearLabWalls','GearLabInterior',G/'GearLabInteriorPaint.png')
    furn=mat('GearLabFurniture','GearLabInterior',house/'Furniture.png',True)
    source=(house/'KaedeHouse.prefab').read_text()
    docs={}
    for section in source.split('--- !u!')[1:]:
        h,d=section.split('\n',1)
        docs[int(h.split('&')[1])]=yaml.safe_load(d)
    parts=[]
    for key,doc in docs.items():
        if 'MeshFilter' not in doc:continue
        tr=docs[key-1]['Transform'];parent=tr['m_Father']['fileID']-1
        group=docs[parent]['GameObject']['m_Name']
        name=docs[key-2]['GameObject']['m_Name']
        if group=='Garden' or (group=='Roof' and name!='Ceiling'):continue
        filename=group+'_'+name+'.asset'
        original=house/'Meshes'/filename
        assert guid(original)==doc['MeshFilter']['m_Mesh']['guid']
        mesh=layout.mesh(group+'/'+name,original,list(tr['m_LocalPosition'].values()),G/'InteriorMeshes'/filename)
        m=docs[key+1]['MeshRenderer']['m_Materials'][0]['guid']
        assert m in (guid(house/'Kaede.mat'),guid(house/'Furniture.mat'))
        assert list(tr['m_LocalScale'].values())==[1]*3 and list(tr['m_LocalRotation'].values())==[0,0,0,1]
        pos='{x: %s, y: %s, z: %s}'%tuple(tr['m_LocalPosition'].values())
        parts.append((parent,name,mesh,pos,paint if m==guid(house/'Kaede.mat') else furn))
    groups=sorted(set(p[0] for p in parts))
    # Mesh contact surfaces in the authored house coordinate system (Unity Y up).
    spots=[('餐椅',x,.87,4.56+side*.683,180 if side>0 else 0,.96,False)
           for x in (-3.01,-2.05) for side in (-1,1)]
    spots+=[('客厅沙发',-2.05,.872,z,-90,1.08,False) for z in (1.31,1.79)]
    spots+=[('书桌椅',2.53,3.832,.056,180,.94,False),('次卧凳',-2.13,3.77,5.788,0,.9,False)]
    spots+=[('主卧床',-2.956,3.97,2.24,0,1.61,True),('次卧床',-3.464,3.97,5.78,0,1.42,True),('书房床',3.462,3.97,2.46,0,1.42,True)]
    ids=[120000+10*j for j in range(len(spots))]
    from doors import bake
    doorIds,doorObjects=bake(paint)
    s=head+node(100000,'GearLab House',0,groups+ids+doorIds,[])
    for n,(label,x,y,z,yaw,radius,bed) in zip(ids,spots):
        x,z=contact(label,x,z)
        rot=math.radians(yaw/2)
        s+=node(n,label,100000,[],[n+2],pos='{x: %g, y: %g, z: %g}'%(x,y,z),rot='{x: 0, y: %g, z: 0, w: %g}'%(math.sin(rot),math.cos(rot)))
        s+=obj(114,n+2,'MonoBehaviour',n)+f'''  m_Enabled: 1
  m_EditorHideFlags: 0
  m_Script: {ref(G/'GearFurnitureSpot.cs',11500000,3)}
  m_Name:
  m_EditorClassIdentifier:
  label: {label}
  bed: {int(bed)}
  radius: {radius}
  floor: {3.35 if y>2 else .45}
'''
    for parent in groups:
        ids=[101000+10*i for i,t in enumerate(parts) if t[0]==parent]
        s+=node(parent,docs[parent]['GameObject']['m_Name'],100000,ids,[])
    for j,(parent,name,mesh,pos,material) in enumerate(parts):
        n=101000+j*10
        s+=node(n,name,parent,[n+4],[n+2,n+3],pos=pos)+renderer(n,[material],mesh)
        # Camera query layer, plus contact with Player (layer 6) only.
        s+=node(n+4,'Room collision',n,[],[n+6],layer=2)+obj(64,n+6,'MeshCollider',n+4)
        s=s.replace(f'--- !u!64 &{n+6}\nMeshCollider:\n',f'--- !u!64 &{n+6}\nMeshCollider:\n  serializedVersion: 5\n')
        s+='''  m_Material: {fileID: 0}
  m_IncludeLayers:
    serializedVersion: 2
    m_Bits: 64
  m_ExcludeLayers:
    serializedVersion: 2
    m_Bits: 4294967231
  m_LayerOverridePriority: 100
  m_IsTrigger: 0
  m_Enabled: 1
  m_Convex: 0
  m_CookingOptions: 30
  m_Mesh: '''+mesh+'\n'
    target=G/'GearLabHouse.prefab'
    save(target,s+doorObjects)
    file=R/'GearLabHouse.asset'
    write(file,file.read_text().split('  prefab:')[0]+'  prefab: '+ref(target,100000,3)+'\n')
    print('House',len(parts),'base meshes and',len(doorIds),'sliding door assemblies')
def gallery():
    # The previous inspection cylinder in its original local space.
    V=[];I=[]
    for j in range(13):
        r=(j-.28)*math.pi/6
        for y in (0,1):V.append((math.sin(r)*8.5,y*8-.05,math.cos(r)*8.5,-math.sin(r),0,-math.cos(r),j,y*8))
        if j<12:I.extend([2*j+i for i in (0,1,2,2,1,3)])
    path=G/'GearLabGallery.asset'
    raw=(A/'KaedeHouse/Meshes/Ground_Floor.asset').read_text()
    raw=re.sub('  m_Name: .*','  m_Name: GearLabGallery',raw)
    raw=re.sub(r'(indexCount: )\d+',r'\g<1>'+str(len(I)),raw)
    raw=re.sub(r'(vertexCount: |m_VertexCount: )\d+',r'\g<1>'+str(len(V)),raw)
    raw=re.sub(r'm_Center: .*','m_Center: {x: 0, y: 3.95, z: 0}',raw)
    raw=re.sub(r'm_Extent: .*','m_Extent: {x: 8.5, y: 4, z: 8.5}',raw)
    raw=re.sub('  m_IndexBuffer: .*','  m_IndexBuffer: '+struct.pack('<72H',*I).hex(),raw)
    raw=re.sub('    m_DataSize: .*','    m_DataSize: 832',raw)
    raw=re.sub('    _typelessdata: .*','    _typelessdata: '+b''.join(struct.pack('<8f',*v) for v in V).hex(),raw)
    save(path,raw,4300000)
    s=head+node(100000,'GearLab Cinema',0,[100010,100020,100030],[],0)
    s+=node(100010,'Gallery',100000,[],[100012,100013])+renderer(100010,[mat('GearLabTwilight','GearLabGallery')],ref(path,4300000))
    for n,name,color,intensity,pitch,yaw in [(100020,'Soft fill','1, g: 0.8, b: 0.65',.12,12,-38),(100030,'Window rim','0.63, g: 0.74, b: 1',.18,26,-145)]:
        p=math.radians(pitch)*.5;q=math.radians(yaw)*.5
        rot='{x: %g, y: %g, z: %g, w: %g}'%(math.sin(p)*math.cos(q),math.cos(p)*math.sin(q),-math.sin(p)*math.sin(q),math.cos(p)*math.cos(q))
        s+=node(n,name,100000,[],[n+2],0,rot=rot)+obj(108,n+2,'Light',n)
        s+=f'''  m_Enabled: 1
  serializedVersion: 10
  m_Type: 1
  m_Shape: 0
  m_Color: {{r: {color}, a: 1}}
  m_Intensity: {intensity}
  m_Range: 10
  m_SpotAngle: 30
  m_CullingMask:
    serializedVersion: 2
    m_Bits: 4294967295
  m_RenderingLayerMask: 1
  m_Lightmapping: 4
  m_ColorTemperature: 6570
  m_Shadows:
    m_Type: 0
'''
    save(R/'GearLabCinema.prefab',s)
if __name__=='__main__':
    residence();gallery()
