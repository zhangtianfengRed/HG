"""Make a residential NPC from the original NpcMale hierarchy and shared assets."""
from pathlib import Path
import hashlib,re,yaml
D=Path(__file__).resolve().parent
A=D.parents[1]/'recreation/Recovered/Assets'
G=A/'ManakaRendering'
P=A/'Resources/GearHusband.prefab'
source=A/'GameObject/NpcMale.prefab'
avatar=A/'Avatar/NpcMaleConbiniAvatar.asset'
script=G/'GearHusband.cs'
parts={'Face':(137653300586273391,'Face_18','01'),
       'Hair':(137911168391889544,'Hair_12','31'),
       'Body':(137372509369336894,'Body_17','31')}
clips={'idle':A/'AnimationClip/NpcIdleMale.001.anim',
       'walk':A/'Resources/SelekaPack/Motions/WalkMale.anim',
       'talkA':A/'AnimationClip/NpcTalk1.anim','talkB':A/'AnimationClip/NpcTalk2.anim'}
def read(p):return p.read_text(encoding='utf-8-sig')
def meta(p):return Path(str(p)+'.meta')
def guid(p):return re.search(r'^guid: (\w+)',read(meta(p)),re.M)[1]
def save(p,s):p.write_text(s,encoding='utf-8',newline='\n')
def declare(p,kind):
    key=hashlib.sha256(('manaka/husband/'+p.name).encode()).hexdigest()[:32]
    if meta(p).exists():assert guid(p)==key
    else:save(meta(p),f'fileFormatVersion: 2\nguid: {key}\n{kind}Importer:\n  externalObjects: {{}}\n'+('  mainObjectFileID: 4300000\n' if kind=='NativeFormat' else ''))
    return key
def documents(path):
    return {int(i):(int(k),body) for k,i,body in re.findall(
        r'--- !u!(\d+) &(\d+)\n([\s\S]*?)(?=--- !u!|\Z)',read(path)) if k in ['1','4','95','137','114','136']}
bodyMesh=G/'GearHusbandBody.asset'
def split_body():
    """Only reorder index triples. The verified Ikemen skin UV island group is bottom left."""
    import numpy as np
    text=read(A/'Mesh/Body_17.asset')
    def field(key):return text.split(key+': ',1)[1].splitlines()[0]
    assert field('m_IndexFormat')=='0' and field('m_VertexCount')=='6200'
    data=bytes.fromhex(field('_typelessdata'))
    verts=np.frombuffer(data,'<f4',6200*10).reshape(-1,10)[:,:3]
    uv=np.frombuffer(data,'<f2',6200*2,6200*40).reshape(-1,2)
    indices=np.frombuffer(bytes.fromhex(field('m_IndexBuffer')),'<u2').reshape(-1,3)
    # Reject a changed layout rather than assigning a boundary triangle by its centre.
    quadrants=uv[indices]<.5
    assert np.all(quadrants==quadrants[:,:1,:])
    skin=quadrants.all(axis=(1,2))
    assert (skin.sum(),(~skin).sum())==(5506,3871)
    stream=bytearray()
    descriptors=''
    def vec(v):
        return '{'+', '.join(f'{axis}: {x:.9g}' for axis,x in zip('xyz',v))+'}'
    for group in (indices[skin],indices[~skin]):
        low=verts[group].min(axis=(0,1)).astype(float)
        high=verts[group].max(axis=(0,1)).astype(float)
        descriptors+=f"""  - serializedVersion: 2
    firstByte: {len(stream)}
    indexCount: {group.size}
    topology: 0
    baseVertex: 0
    firstVertex: {group.min()}
    vertexCount: {int(group.max())-int(group.min())+1}
    localAABB:
      m_Center: {vec((high+low)/2)}
      m_Extent: {vec((high-low)/2)}
"""
        stream.extend(group.tobytes())
    text=text.replace('  m_Name: Body\n','  m_Name: GearHusbandBody\n')
    text=re.sub(r'  m_SubMeshes:\n[\s\S]*?  m_Shapes:', '  m_SubMeshes:\n'+descriptors+'  m_Shapes:',text)
    text=text.replace('  m_IndexBuffer: '+field('m_IndexBuffer'),'  m_IndexBuffer: '+stream.hex())
    declare(bodyMesh,'NativeFormat')
    save(bodyMesh,text)
def build():
    docs=documents(source)
    data={i:next(iter(yaml.safe_load(s).values())) for i,(k,s) in docs.items() if k in (1,4,95,137)}
    root=1709254077376921
    animator=95384533402719018
    capsule,behavior=13600100,11400100
    tr={d['m_GameObject']['fileID']:i for i,d in data.items() if 'm_Father' in d}
    keep={animator}
    def include(i):
        while i and i not in keep:
            keep.update((i,data[i]['m_GameObject']['fileID']))
            i=data[i]['m_Father']['fileID']
    # Include all rig joints, even ones unused by the selected renderers.
    for go,i in tr.items():
        if data[go]['m_Name'].startswith('J_'):include(i)
    split_body()
    for part,(rid,name,_) in parts.items():
        r=data[rid]
        mat=A/'Material'/('NpcMaleIkemenFace.mat' if part=='Face' else 'NpcMaleIkemenBody.mat')
        assert r['m_Mesh']['guid']==guid(A/f'Mesh/{name}.asset')
        assert len(r['m_Materials'])==1 and r['m_Materials'][0]['guid']==guid(mat)
        assert guid(A.parent/'Packages/jp.lilxyzw.liltoon/Shader/lts_trans.shader') in read(mat)
        include(tr[r['m_GameObject']['fileID']])
        for bone in r['m_Bones']+[r['m_RootBone']]:include(bone['fileID'])
        keep.add(rid)
    out=read(source).split('--- !u!')[0]
    for i,(k,s) in docs.items():
        if i not in keep:continue
        if k==1:
            ids=[c['component']['fileID'] for c in data[i]['m_Component'] if c['component']['fileID'] in keep]
            if i==root:
                ids.extend([capsule,behavior])
                s=s.replace('m_Name: NpcMale','m_Name: GearHusband')
            s=re.sub(r'  m_Component:\n[\s\S]*?  m_Layer: \d+', '  m_Component:\n'+''.join(
                f'  - component: {{fileID: {j}}}\n' for j in ids)+'  m_Layer: '+('2' if i==root else '30'),s)
            s=s.replace('m_IsActive: 0','m_IsActive: 1')
        elif k==4:
            children=[c['fileID'] for c in data[i]['m_Children'] if c['fileID'] in keep]
            block=''.join(f'\n  - {{fileID: {j}}}' for j in children) or ' []'
            s=re.sub(r'  m_Children:[\s\S]*?\n  m_Father:', '  m_Children:'+block+'\n  m_Father:',s)
        elif k==95:
            assert guid(avatar) in s and guid(A/'AnimatorController/Npc.controller') in s
            s=re.sub(r'  m_Controller: .*','  m_Controller: {fileID: 0}',s)
            s=s.replace('m_CullingMode: 1','m_CullingMode: 0').replace('m_ApplyRootMotion: 1','m_ApplyRootMotion: 0')
        elif k==137 and i==parts['Body'][0]:
            # Keep the converted transparent material for both slots, including its blend state.
            s=s.replace(data[i]['m_Mesh']['guid'],guid(bodyMesh))
            row=re.search(r'  m_Materials:\n(  - \{fileID: 2100000, .*\}\n)',s)[1]
            s=s.replace(row,row*2)
        out+=f'--- !u!{k} &{i}\n'+s
    common=f"""  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_GameObject: {{fileID: {root}}}
"""
    out+=f"""--- !u!136 &{capsule}
CapsuleCollider:
  serializedVersion: 2
{common}  m_Material: {{fileID: 0}}
  m_IncludeLayers:
    serializedVersion: 2
    m_Bits: 64
  m_ExcludeLayers:
    serializedVersion: 2
    m_Bits: 4294967231
  m_LayerOverridePriority: 100
  m_IsTrigger: 0
  m_ProvidesContacts: 0
  m_Enabled: 1
  m_Radius: 0.255
  m_Height: 1.64
  m_Direction: 1
  m_Center: {{x: 0, y: 0.82, z: 0}}
--- !u!114 &{behavior}
MonoBehaviour:
{common}  m_Enabled: 1
  m_EditorHideFlags: 0
  m_Script: {{fileID: 11500000, guid: {declare(script,'Mono')}, type: 3}}
  m_Name:
  m_EditorClassIdentifier:
  home: {{x: -5.08, y: 0.481, z: 4.18}}
  window: {{x: -5.08, y: 0.481, z: 1.88}}
  face: {{fileID: {parts['Face'][0]}}}
  hair: {{fileID: {parts['Hair'][0]}}}
  body: {{fileID: {parts['Body'][0]}}}
"""
    for key,c in clips.items():out+=f'  {key}: {{fileID: 7400000, guid: {guid(c)}, type: 2}}\n'
    declare(P,'Prefab')
    save(P,out)
    print(P,len(keep)+2,'objects/components')
if __name__=='__main__':build()
