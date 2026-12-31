"""GearLabLook house integration. Read-only Python checks without a Unity process."""
from pathlib import Path
import csv,hashlib
import tree_sitter as ts
import tree_sitter_c_sharp as cs
import yaml
folder=Path(__file__).resolve().parent
import runpy,re,numpy as np
v=runpy.run_path(str(folder.parent/'verify.py'))
A=v['A']
# Include every decoration, door, ceiling and furnishing, regardless of physics.
triangles={}
for row in v['rows']:
    if row['part'].startswith('Garden/') or row['part'] in ('Roof/Gables','Roof/StandingSeams'):continue
    content=(A/'ManakaRendering/InteriorMeshes'/Path(row['asset']).name).read_text()
    def field(name):return content.split(name+': ',1)[1].split('\n',1)[0]
    V=np.frombuffer(bytes.fromhex(field('_typelessdata')),'<f4').reshape(-1,8)
    I=np.frombuffer(bytes.fromhex(field('m_IndexBuffer')),'<u4' if int(field('m_IndexFormat')) else '<u2').reshape(-1,3)
    triangles[row['part']]=(V[:,:3]+v['transforms'][row['guid']])[I]
import sliders
base=np.concatenate(list(triangles.values())).astype('f')
T=np.concatenate([base]+[p[:,:,:3] for p in sliders.parts()]).astype('f')
scene=v['rc'].EmbreeScene()
mesh=v['TriangleMesh'](scene,T.reshape(-1,3),np.arange(T.size//3,dtype='i').reshape(-1,3))
sliders.check(base,scene)
def cast(p,d):
    return scene.run(np.array(p,'f'),np.tile(d,(len(p),1)).astype('f'),output=1)['tfar']
print(len(triangles),'base meshes + 27 door meshes;',len(T),'triangles including non-colliders')

def read(p):return p.read_text(encoding='utf-8-sig')
parser=ts.Parser(ts.Language(cs.language()))
render=A/'ManakaRendering'
source=render/'GearLabHouse.cs'
for path in [source,A/'Restored/GearLabActions.cs',render/'GearSlidingDoor.cs',render/'GearLabLook.cs',render/'GearLabCinema.cs',render/'ManakaLookFeature.cs']:
    assert not parser.parse(path.read_bytes()).root_node.has_error,path
look=read(render/'GearLabLook.cs')
cinema=read(render/'GearLabCinema.cs')
stage=read(source)
lab=read(A/'Restored/GearLab.cs')
asset=A/'Resources/GearLabHouse.asset'
shader=A/'Resources/shaders/GearLabInterior.shader'
surface=read(shader)
config=yaml.safe_load(read(asset).split('&11400000\n',1)[1])['MonoBehaviour']
guid=v['guid']
assert len({guid(p) for p in [source,asset,shader]})==3
assert config['m_Name']==asset.stem and 'Resources.Load<GearLabHouse>("GearLabHouse")' in stage
for name,path,fid in [('m_Script',source,11500000),('prefab',render/'GearLabHouse.prefab',100000)]:
    assert config[name]==dict(fileID=fid,guid=guid(path),type=3)
objs=v['objs']
assert objs[100000]['GameObject']['m_Name']=='KaedeHouse'
parts=set()
for ref in objs[100001]['Transform']['m_Children']:
    parent=objs[ref['fileID']]['Transform']
    assert list(parent['m_LocalPosition'].values())==[0]*3
    assert list(parent['m_LocalScale'].values())==[1]*3
    assert list(parent['m_LocalRotation'].values())==[0,0,0,1]
    def name_of(t):return objs[t['m_GameObject']['fileID']]['GameObject']['m_Name']
    for child in parent['m_Children']:
        t=objs[child['fileID']]['Transform']
        assert not t['m_Children']
        parts.add(name_of(parent)+'/'+name_of(t))
assert parts=={r['part'] for r in v['rows']}
assert {'Upper/Floor','Ground/Stairs','Roof/Ceiling'}<=parts
prefab=read(render/'GearLabHouse.prefab')
assert prefab.count('MeshCollider:')==len(triangles)+9==53 and prefab.count('BoxCollider:')==18
assert prefab.count('MeshFilter:')==prefab.count('MeshRenderer:')==71
assert prefab.count('m_Layer: 2\n')==71 and prefab.count('m_Layer: 30\n')>=71
assert prefab.count('m_Bits: 4294967231')==71 and prefab.count('m_Bits: 64\n')==71
assert prefab.count(guid(render/'GearFurnitureSpot.cs'))==11
assert 'anchor-rotation*room.floor' in stage and 'SetPositionAndRotation' not in stage.split('public void Frame(')[1]
anchors=[]
for part in prefab.split('--- !u!1 &')[1:]:
    if guid(render/'GearFurnitureSpot.cs') not in part:continue
    point=np.array(list(yaml.safe_load(part.split('m_LocalPosition: ')[1].splitlines()[0]).values()))
    bed='  bed: 1' in part
    label=part.split('  label: ')[1].splitlines()[0]
    radius=float(part.split('  radius: ')[1].splitlines()[0])
    floor=float(part.split('  floor: ')[1].splitlines()[0])
    height=.25-cast([point+[0,.25,0]],[0,-1,0])[0]
    assert -.075<height<.075,(label,point,height)
    # At least one clear approach within range, with a 0.2 m player capsule and a line of sight.
    phi=np.arange(48)*np.pi/24
    ring=np.c_[np.sin(phi),phi*0,np.cos(phi)]
    walk=np.vstack([point+[0,floor-point[1],0]+r*ring for r in np.linspace(.45,radius-.015,9)])
    ok=np.abs(cast(walk+[0,.15,0],[0,-1,0])-.15)<.06
    for off in ring[::6]:
        ok&=cast(walk+[0,.065,0]+.205*off,[0,1,0])>1.62
    mid=walk+[0,1.22,0]
    delta=point-mid;delta[:,1]=0
    ok&=scene.run(mid.astype('f'),delta.astype('f'),output=1)['tfar']>=1
    assert ok.any(),(label,point)
    print('Approach',label,point,round(float(height),4),'m surface difference,',ok.sum(),'clear probes')
    anchors.append(label)
assert len(anchors)==11
for row in v['rows']:
    assert row['guid'] not in prefab
    if row['part'] in triangles:
        assert prefab.count(guid(render/'InteriorMeshes'/Path(row['asset']).name))==2
assert 'Object.Instantiate(house.prefab)' in stage
assert 'public bool UseFade {get;private set;}=true;' in stage and 'if(UseFade)ProjectPose(' in stage
assert 'if(!UseFade)return;' in stage and 'UseFade=enabled;' in stage
assert 'if(InHouse && !house.UseFade)house.Resolve(camera,center,previousFov);' in cinema
assert cinema.count('house.Resolve(')==1 and 'fieldOfView' not in cinema.split('public void Frame(')[1]
assert 'view.position=' not in stage.split('public void Resolve(')[0]+cinema and 'view.transform.position=center+' in lab
assert 'house.SetFade(enabled);' in cinema and cinema.count('camera.fieldOfView=previousFov;')==2
assert 'cameraModes={"局部淡出","原版避障"}' in look and 'cinema.SetFade(requestedCamera==0)' in look
def resolver(s):return s.split('public void Resolve(')[1].split('public void Dispose(')[0].strip()
assert resolver(stage)==resolver(read(folder.parents[1]/'husband/before/GearLabHouse.cs'))
print('Default local fade, reset on switch, original collision method matches archived source.')
assert 'Input.mouseScrollDelta.y' in lab and 'view.transform.LookAt(center)' in lab
assert 'house.Frame(camera,actor,center,focus,left,right)' in cinema
assert 'Resources.Load<GameObject>("GearLabCinema")' in cinema
assert 'new GameObject' not in stage+cinema and 'AddComponent<' not in stage+cinema
assert 'm_Name: "Gallery"' in read(A/'Resources/GearLabCinema.prefab')
paint=render/'GearLabInteriorPaint.png'
for mat,img in [('GearLabWalls',paint),('GearLabFurniture',A/'KaedeHouse/Furniture.png')]:
    material=render/(mat+'.mat')
    assert guid(material) in prefab and guid(img) in read(material) and guid(shader) in read(material)
from PIL import Image
with Image.open(paint) as tex:
    assert tex.mode=='RGBA' and tex.size==(4096,4096)
    assert set(np.unique(np.asarray(tex)[:,:,3]))=={0,126,255}
assert 'alphaUsage: 1' in read(Path(str(paint)+'.meta'))
for key in ['_RoomOrigin','_RoomView','_LeftContact','_RightContact']:
    assert key in stage and key in surface
feature=read(render/'ManakaLookFeature.cs')
assert 'House?.BeginView()' in look and 'GearLabHouse.Stage.EndView()' in look
assert 'Shader.SetGlobalVector(FadeId,Vector4.zero)' in stage
assert 'studio.House?.UseFade==true' in feature and 'RenderPassEvent.AfterRenderingTransparents' in feature
assert feature.index('EnqueuePass(roomFade)')<feature.index('outline<=0')
assert 'new ShaderTagId("GearRoomFade")' in feature and 'RenderQueueRange.opaque, 1 << 30' in feature
assert feature.index('EnqueuePass(roomDepth)')<feature.index('EnqueuePass(roomFade)')
assert 'RenderPassEvent.BeforeRenderingOpaques' in feature and 'new ShaderTagId("GearRoomDepth")' in feature
assert 'ConfigureTarget(depth)' in feature and 'SetGlobalTexture("_GearRoomDepth", depth.nameID)' in feature
assert 'depth?.Release()' in feature and 'TEXTURE2D_X_FLOAT(_GearRoomDepth)' in surface
full=surface.split('"LightMode"="GearRoomDepth"')[1].split('ENDHLSL')[0]
assert 'ZWrite On' in full and 'clip(' not in full and 'RoomFade(' not in full
overlay=surface.split('half4 RoomOverlay(')[1].split('ENDHLSL')[0]
assert 'clip(f-0.0001)' in overlay and '0.9999-f' not in overlay
assert 'clip(z+max(0.0003,0.00025*z)+TransformWorldToView(i.world).z)' in overlay
assert 'lerp(1.0,opacity,f)' in overlay and 'RoomContour(pixel,width,invZ)' in overlay
assert 'GearRoomFade' in surface and 'Blend SrcAlpha OneMinusSrcAlpha' in surface and 'ZWrite Off' in surface
assert surface.count('clip(0.0001-RoomFade(i.world))')==2
assert all(k in stage and k in surface for k in ('_GearRoomBounds','_GearRoomFade','_GearRoomPose'))
assert 'DepthOnly' in surface and 'UniversalForward' in surface
assert surface.count('{')==surface.count('}') and surface.count('ENDHLSL')==5
assert 'studioLook.DrawFormLevel()' in lab and 'KeyCode.F7' in look and 'KeyCode.F6' in look
assert 'if(returnToDay)SetCinema(false)' in look and 'SetCinema(false)' in look.split('void OnDisable()')[1]
assert 'if(!active)SetHouse(false)' in cinema and 'house?.Dispose()' in cinema
assert 'studioFloor.forceRenderingOff=active || studioWasHidden' in cinema
assert 'previewFloor.forceRenderingOff=active || previewWasHidden' in cinema and 'previewFloor.forceRenderingOff=previewWasHidden' in cinema
print('C# syntax, prefab hierarchy, resource links, shader passes, layer, input and restore hooks OK')
rooms=re.findall(r'new Room\("([^"]+)",([^)]+)\)',stage)
assert len(rooms)==len(set(n for n,_ in rooms))==7
angles=np.arange(64)*np.pi/32
disk=np.vstack([np.zeros((1,3))]+[r*np.stack([np.sin(angles),angles*0,np.cos(angles)],axis=1) for r in np.linspace(.02,.34,17)])
for name,coords in rooms:
    x,y,z,yaw,wx,wy,wz=[float(a[:-1]) for a in coords.split(',')]
    pt=np.array([x,y,z])
    window=np.array([wx,wy,wz])
    ray=window-(pt+[0,1.05,0])
    hit=cast([pt+[0,1.05,0]],ray)[0]
    assert .9<hit<1.05,(name,hit)
    p=pt+disk
    d=cast(p+[0,.10,0],[0,-1,0])
    h=cast(p+[0,.035,0],[0,1,0])+.035
    a=np.deg2rad(yaw)
    back=cast([pt+[0,1.3,0]],[np.sin(a),0,-np.cos(a)])[0]
    print('%s  centre offset %.3f m, disk max floor variation %.3f m, headroom %.3f m, backdrop %.3f m'%(name,d[0]-.1,max(abs(d-.1)),min(h),back))
    assert abs(d[0]-.1)<.001 and max(abs(d-.1))<.015 and min(h)>1.95 and .34<back<9
    # Probe the original GearLab full-length view, wide 16:9 viewport.
    front=np.array([-np.sin(a),0,np.cos(a)])
    up=np.array([0,1,0])
    tilt=np.deg2rad(5)
    cam=front*np.cos(tilt)+up*np.sin(tilt)
    center=pt+up*.86
    right=np.cross(front,up)
    vertical=up*np.cos(tilt)-front*np.sin(tilt)
    arm=3.1
    eye=center+cam*arm
    tan=np.tan(np.deg2rad(19))
    print('    lens %.3fm, fov %.1f'%(arm,2*np.rad2deg(np.arctan(tan))))
    ring=.115*(np.outer(np.cos(angles),right)+np.outer(np.sin(angles),vertical))
    legacyArm=min(3.1,min(cast(np.vstack([center,center+ring]),cam))-.15)
    assert legacyArm>1.2,(name,legacyArm)
    legacyFov=min(68,2*np.rad2deg(np.arctan(tan*3.1/legacyArm)))
    print('    original collision mode estimate %.3fm, fov %.1f'%(legacyArm,legacyFov))
    sx,sy=np.mgrid[-1:1:49j,-1:1:31j].reshape(2,-1)
    rays=-cam+tan*(np.outer(sx*16/9,right)+np.outer(sy,vertical))
    depth=scene.run(np.tile(eye,(len(rays),1)).astype('f'),rays.astype('f'),output=1)['tfar']
    print('    default camera geometry hits %d / %d'%((depth<15).sum(),len(rays)))
    assert (depth<15).all()
print(len(rooms)*len(disk),'vertical probe pairs, radius 0.34 m. Not a dynamic pose test.')
actions=read(A/'Restored/GearLabActions.cs')
assert 'room.SlideDoors(player.transform.position,Time.deltaTime)' in actions
assert 'door.Toggle(player.transform.position)' in actions and 'if(door)return door.CanToggle(feet);' in actions
assert 'TryInteraction(out var door,out var spot)' in actions
assert actions.count('TryInteraction(out var door,out var spot)')==2
assert 'door?door.label+"门":spot?spot.label:"外套"' in actions
assert 'interactionHint="按 F 互动（"+label+"）";' in actions and 'actionMenu.Prompt(spot,interactionHint)' in actions
assert 'if(moved)Physics.SyncTransforms()' in stage
print('Door prefab, movement at 24/30/60/120 Hz, room, camera and furniture checks OK. Checking shared wardrobe digests next.')
# The archived cinema test knows only three shared scripts. Account for the
# later wardrobe and motion changes explicitly, checking every current digest.
archive=folder.parents[1]/'visual/cinema/before'
# Source exports predate the shared action manager. Its independent manifest
# tracks these three current integration scripts. Do not rewrite source evidence.
motion=dict(csv.reader(read(folder.parents[1]/'motion-manager/manifest.csv').splitlines()))
shared={Path('Restored')/n:motion['Restored/'+n] for n in ('GearLab.cs','SourceWardrobe.cs','SourceWardrobeLocal.cs')}
for s in ['hypnoworker','roxanne','love-room','lovehotel','ntr-master']:
    for f in ['manifest.csv','cast-manifest.csv'] if s=='hypnoworker' else ['manifest.csv']:
        old=dict(csv.reader(read(archive/(s+'-'+f)).splitlines()))
        new=dict(csv.reader(read(A.parents[3]/s/'evidence'/f).splitlines()))
        assert old.pop('path')==new.pop('path')=='sha256'
        assert old.keys()==new.keys()
        delta={Path(k).name for k in new if new[k]!=old[k]}
        assert delta<={'GearLab.cs','MissionsPreview.cs','SourceWardrobe.cs','SourceWardrobeActor.cs','SourceWardrobeLocal.cs','SourceWardrobeFigure.cs','SourceWardrobeUrp.cs','SourceWardrobeAppearance.cs'}
        for k,value in new.items():
            expected=shared.get(Path(k),value)
            if expected!=value:print('Earlier source record, checked against motion-manager:',k)
            assert hashlib.sha256((A/k).read_bytes()).hexdigest()==expected,k
        print(s,f,'current hashes OK. Changes vs historical baseline:',', '.join(sorted(delta)))
print('GearLab housing static checks OK')
