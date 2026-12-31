"""Read-only integration checks, offline mesh probe and optional bind-pose preview."""
import sys,runpy,csv
from functools import lru_cache
from build import *
import numpy as np
from PIL import Image
import tree_sitter as ts,tree_sitter_c_sharp as cs
sys.path.append(str(D.parent/'house/deps'))
from embreex import rtcore_scene as rc
from embreex.mesh_construction import TriangleMesh

def load(p):return {i:next(iter(yaml.safe_load(s).values())) for i,(_,s) in documents(p).items()}
o=load(P)
raw=documents(source)
tr={d['m_GameObject']['fileID']:i for i,d in o.items() if 'm_Father' in d}
cfg=o[11400100]
house=G/'GearLabHouse.cs'
actions=A/'Restored/GearLabActions.cs'
parser=ts.Parser(ts.Language(cs.language()))
for f in [script,house,actions,G/'GearLabLook.cs']:
    assert not parser.parse(f.read_bytes()).root_node.has_error,f
assert 'Resources.Load<GameObject>("GearHusband")' in read(house)
assert 'Object.Instantiate(resident,root.transform,false)' in read(house)
assert 'room.Husband.Tick(player.transform.position,Time.deltaTime,usingSpot?null:player.CharacterController)' in read(actions)
assert read(P).count('MonoBehaviour:')==1 and read(P).count('SkinnedMeshRenderer:')==3
assert cfg['m_Script']['guid']==guid(script)
assert all(int(i)==0 or int(i) in o for i in re.findall(r'\{fileID: (\d+)\}',read(P)))
def xyz(v):return np.array([v[k] for k in 'xyz'])
@lru_cache(None)
def world(i):
    t=o[i]
    x,y,z,w=t['m_LocalRotation'].values()
    m=np.eye(4)
    m[:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
                        [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
                        [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])*xyz(t['m_LocalScale'])
    m[:3,3]=xyz(t['m_LocalPosition'])
    parent=t['m_Father']['fileID']
    return world(parent)@m if parent else m
def path(i):
    parent=o[i]['m_Father']['fileID']
    return (path(parent)+'/'+o[o[i]['m_GameObject']['fileID']]['m_Name']).strip('/') if parent else ''
for go,i in tr.items():
    assert o[go]['m_IsActive']
    for c in o[go]['m_Component']:assert o[c['component']['fileID']]['m_GameObject']['fileID']==go
    for c in o[i]['m_Children']:assert o[c['fileID']]['m_Father']['fileID']==i
    parent=o[i]['m_Father']['fileID']
    if parent:assert {'fileID':i} in o[parent]['m_Children']
    orig=yaml.safe_load(raw[i][1])['Transform']
    for k in ['m_Father','m_LocalRotation','m_LocalPosition','m_LocalScale']:assert o[i][k]==orig[k]
actor=o[95384533402719018]
assert actor['m_Avatar']['guid']==guid(avatar) and actor['m_Controller']['fileID']==0 and not actor['m_ApplyRootMotion']
avatarPaths=set(re.findall(r'^    \d+: (Armature.*)$',read(avatar),re.M))
used=set(path(i) for i in tr.values())
assert len(avatarPaths)>100 and all('/J_Sec_Hair' in s for s in avatarPaths-used)
bindings=re.findall(r'    - m_BoneName: (.*)\n      m_HumanName: (.*)',read(avatar))
ambiguous=[(joint,role) for joint,role in bindings if sum(p.split('/')[-1]==joint for p in used)!=1]
assert ambiguous==[('J_Sec_Hair1_03','Jaw')],ambiguous
print('Hierarchy:',len(tr),'transforms,',len(avatarPaths&used),'of',len(avatarPaths),'Avatar paths match. Unmatched paths are secondary hair.')
print(len(bindings)-1,'unique human joints. Original optional Jaw maps to a hair name in multiple branches. Mouth uses the face shape instead.')
controller=read(A/'AnimatorController/Npc.controller')
for label,p in clips.items():
    s=read(p)
    assert cfg[label]['guid']==guid(p) and s.count('    classID: 95')==130
    orig=A/'AnimationClip'/p.name
    assert guid(orig) in controller and s.split('  m_Events:')[0]==read(orig).split('  m_Events:')[0]
    assert 'm_LoopTime: 1' in s and 'm_Legacy: 0' in s
    print(label,p.name,'130 Animator channels, loop',re.search('m_StopTime: (.*)',s)[1],'s')
assert 'actor.fireEvents=false' in read(script) and 'graph.Destroy()' in read(script)
assert all(('name: '+k+'\n') in read(A/'Mesh/Face_18.asset') for k in ['Fcl_EYE_Close','Fcl_MTH_A'])
assert cfg['face']['fileID']==parts['Face'][0]
shader=A.parent/'Packages/jp.lilxyzw.liltoon/Shader/lts_trans.shader'
assert 'UsePass "Hidden/ltspass_transparent/FORWARD"' in read(shader)
assert 'Includes/lil_pass_forward.hlsl' in read(shader.parent/'ltspass_transparent.shader')
assert 'GearLabDiffuse(fd)' in read(shader.parent/'Includes/lil_pass_forward_normal.hlsl')
look=read(G/'GearLabLook.cs')
assert 'slotRoles[i] : role' in look and 'r.SetPropertyBlock(block,i)' in look
assert 'tag=="Skin"' in look and 'eye || face || skin || hair ? Vector4.zero' in look
assert 'new[]{"Skin","Cloth"}' in read(script)
assert all(f'SetSurface({key},{key}.sharedMaterials,"{key.title()}",true)' in read(script) for key in ['face','hair'])
def verify_split(m,original,idx,verts,uv):
    # Apart from descriptors and index order, every data block must be identical.
    def unchanged(text):
        text=re.sub(r'  m_SubMeshes:\n[\s\S]*?  m_Shapes:', '  m_Shapes:',text)
        return re.sub(r'^  (m_Name|m_IndexBuffer): .*$','',text,flags=re.M)
    assert unchanged(m)==unchanged(original)
    desc=yaml.safe_load(m.split('  m_SubMeshes:\n')[1].split('  m_Shapes:')[0])
    assert len(desc)==2
    src=np.frombuffer(bytes.fromhex(original.split('  m_IndexBuffer: ')[1].splitlines()[0]),'<u2').reshape(-1,3)
    assert sorted(map(tuple,idx))==sorted(map(tuple,src))
    start=0
    for slot,d in enumerate(desc):
        assert d['firstByte']==start*6 and d['topology']==d['baseVertex']==0
        stop=start+d['indexCount']//3
        sub=idx[start:stop]
        assert d['firstVertex']==sub.min() and d['vertexCount']==np.ptp(sub)+1
        box=d['localAABB']
        assert (np.abs(verts[sub,:3]-xyz(box['m_Center']))<=xyz(box['m_Extent'])+1e-6).all()
        # Check all corners, edge midpoints and internal points against the atlas.
        for w in np.array([[1,0,0],[0,1,0],[0,0,1],[.5,.5,0],[0,.5,.5],[.5,0,.5],[1/3]*3]):
            sample=np.einsum('ijk,j->ik',uv[sub],w)
            assert np.all((sample<.5).all(1)==(slot==0))
        print(('Skin','Cloth')[slot],len(sub),'triangles; complete UV and index partition OK')
        start=stop
    assert start==len(src)==9377
tri=[];textures=[];groups=[]
for part,(rid,name,num) in parts.items():
    r=o[rid]
    sourceMesh=A/f'Mesh/{name}.asset'
    meshFile=bodyMesh if part=='Body' else sourceMesh
    m=read(meshFile)
    old=yaml.safe_load(raw[rid][1])['SkinnedMeshRenderer']
    for key in ('m_Bones','m_RootBone','m_BlendShapeWeights'):assert r[key]==old[key]
    assert cfg[part.lower()]['fileID']==rid and r['m_Mesh']['guid']==guid(meshFile)
    mat=A/'Material'/('NpcMaleIkemenFace.mat' if part=='Face' else 'NpcMaleIkemenBody.mat')
    assert r['m_Materials']==old['m_Materials']*(2 if part=='Body' else 1)
    material=yaml.safe_load(read(mat).split('&2100000\n')[1])['Material']
    props=material['m_SavedProperties']
    floats=props['m_Floats']
    assert material['m_CustomRenderQueue']==3000 and material['m_Shader']['guid']==guid(shader)
    assert all(floats[k]==v for k,v in dict(_Cutoff=.001,_TransparentMode=2,_SrcBlend=1,
        _DstBlend=10,_ZWrite=1,_Cull=2,_UseShadow=1,_OutlineWidth=0,_AlphaToMask=0).items())
    for flag in ['_UseReflection','_UseMatCap','_UseMatCap2nd']:
        assert floats.get(flag,0)==0 and re.search(flag+r'\s+.*= 0\b',read(shader))
    tex=A/f'Texture2D/texture_{num}_2.png'
    assert r['m_Materials'][0]['guid']==guid(mat) and props['m_TexEnvs']['_MainTex']['m_Texture']['guid']==guid(tex)
    assert all(k in read(meta(tex)) for k in ['enableMipMap: 1','sRGBTexture: 1','alphaUsage: 1','filterMode: 2','aniso: 8'])
    textures.append(np.asarray(Image.open(tex)))
    def field(k):return m.split(k+': ',1)[1].splitlines()[0]
    n=int(field('m_VertexCount'))
    data=bytes.fromhex(field('_typelessdata'))
    verts=np.frombuffer(data,'<f4',n*10).reshape(n,10)
    rigid=part=='Face'
    uv=np.frombuffer(data,'<f4' if rigid else '<f2',n*2,(40*n+15)//16*16).reshape(n,2)
    assert np.isfinite(uv).all()
    idx=np.frombuffer(bytes.fromhex(field('m_IndexBuffer')),'<u2').reshape(-1,3)
    assert idx.max()<n
    if part=='Body':verify_split(m,read(sourceMesh),idx,verts,uv)
    t=textures[-1]
    u,v=uv[idx].astype(float).mean(1).T
    alpha=t[((1-v)*len(t)).astype(int)%len(t),(u*len(t)).astype(int)%len(t),3]
    low=((alpha>0)&(alpha<128)).sum()
    assert low>0
    print(part,mat.stem,'Transparent, queue 3000, cutoff 0.001;',low,'centres with alpha 1..127 at mip 0')
    binds=np.array(re.findall(r'e\d\d: ([^\n]+)',m.split('  m_BindPose:')[1].split('  m_BoneNameHashes:')[0]),float).reshape(-1,4,4)
    bones=[b['fileID'] for b in r['m_Bones']]
    assert len(bones)==len(binds)==118
    matrices=np.stack([world(i) for i in bones])@binds
    if rigid:
        joints=np.frombuffer(data,'<i4',n,n*48).reshape(n,1)
        weights=np.ones((n,1))
    else:
        rawSkin=np.frombuffer(data,'<f4',n*8,len(data)-n*32).reshape(n,8)
        weights=rawSkin[:,:4]
        joints=rawSkin[:,4:].view('<i4')
    assert np.allclose(weights.sum(axis=1),1,atol=.001) and joints.min()>=0 and joints.max()<118
    skin=(matrices[joints]*weights[:,:,None,None]).sum(1)
    positions=np.c_[verts[:,:3],np.ones(n)]
    mapped=np.einsum('ijk,ik->ij',skin,positions)[:,:3]
    normals=np.einsum('ijk,ik->ij',skin[:,:3,:3],verts[:,3:6])
    delta=np.linalg.norm(mapped-(positions@world(tr[r['m_GameObject']['fileID']]).T)[:,:3],axis=1)
    print(part,n,'vertices',len(idx),'triangles, bind offset p95/max mm',np.round(np.percentile(delta,[95,100])*1000,3),'Y',mapped[:,1].min().round(3),mapped[:,1].max().round(3))
    tri.append(np.c_[mapped,normals,uv][idx])
    groups.extend([len(tri)-1]*len(idx))
T=np.concatenate(tri).astype('f')
sole=float(T[:,:,1].min())
assert 1.5<T[:,:,1].max()<1.9
assert abs(cfg['home']['y']+sole-.464)<.001 and cfg['window']['y']==cfg['home']['y']
if '--preview' in sys.argv:
    scene=rc.EmbreeScene()
    mesh=TriangleMesh(scene,T[:,:,:3].copy().reshape(-1,3),np.arange(T.shape[0]*3,dtype='i').reshape(-1,3))
    def render(w,h,height,span,yaw):
        y,x=np.mgrid[0:h,0:w].reshape(2,-1)
        front=np.array([np.sin(yaw),0,np.cos(yaw)])
        right=np.array([-front[2],0,front[0]])
        origins=(front*2+[0,height,0]+(x[:,None]-w/2)*span/w*right+(h/2-y[:,None])*span/w*[0,1,0]).astype('f')
        # Front-to-back alpha composite for atlas inspection only. No Unity lighting.
        pixels=np.zeros((len(x),3),dtype='f')
        remaining=np.ones(len(x),dtype='f')
        partIds=np.asarray(groups)
        remain=np.arange(len(x))
        for step in range(12):
            if not len(remain):break
            r=scene.run(origins[remain],np.tile(-front,(len(remain),1)).astype('f'),output=1)
            good=r['primID']>=0
            ids=r['primID'][good];remain=remain[good]
            u,v=r['u'][good,None],r['v'][good,None]
            hit=T[ids,0]*(1-u-v)+T[ids,1]*u+T[ids,2]*v
            rgba=np.zeros((len(hit),4))
            for g,tex in enumerate(textures):
                pick=partIds[ids]==g
                size=len(tex)
                tx=hit[pick,6]*size-.5
                ty=(1-hit[pick,7])*size-.5
                x0=np.floor(tx).astype(int)
                y0=np.floor(ty).astype(int)
                fx=(tx-x0)[:,None]
                fy=(ty-y0)[:,None]
                def row(iy):
                    return tex[iy%size,x0%size]*(1-fx)+tex[iy%size,(x0+1)%size]*fx
                rgba[pick]=row(y0)*(1-fy)+row(y0+1)*fy
            alpha=rgba[:,3]/255.
            alpha[alpha<.001]=0
            light=.75+.25*np.clip(hit[:,3:6]@[.4,.58,.7],0,1)
            pixels[remain]+=rgba[:,:3]*(remaining[remain]*alpha*light)[:,None]
            remaining[remain]*=1-alpha
            more=remaining[remain]>.001
            remain=remain[more]
            origins[remain]=hit[more,:3]-front*.00002
        pixels+=remaining[:,None]*[220,228,236]
        return pixels.reshape(h,w,3).clip(0,255).astype('uint8')
    panel=np.hstack([render(1300,1536,.82,1.49,0),render(960,1536,1.42,.46,.38)])
    Image.fromarray(panel).resize((1130,768),Image.Resampling.LANCZOS).save(D/'bind.png')
if '--house' in sys.argv:
    sys.path.insert(0,str(D.parent/'house/gearlab'))
    v=runpy.run_path(str(D.parent/'house/gearlab/check.py'))
    centers=np.linspace(xyz(cfg['home']),xyz(cfg['window']),117)
    centers[:,1]+=sole
    probes=(centers[:,None]+v['disk'][None]).reshape(-1,3)
    floor=v['cast'](probes+[0,.06,0],[0,-1,0])
    ceiling=v['cast'](probes+[0,.03,0],[0,1,0])
    clearance=min(np.linalg.norm(centers-np.array([float(x[:-1]) for x in coords.split(',')[:3]]),axis=1).min() for _,coords in v['rooms'])
    print('Living room',len(probes),'vertical probe pairs. Nearest spawn',round(clearance,3),'m. Floor variation',max(abs(floor-.06)),'m. Min headroom',min(ceiling)+.03,'m')
    assert max(abs(floor-.06))<.002 and min(ceiling)>1.85 and clearance>1.0
print('Static validation OK. No Unity compilation or playback.')
