"""Offline validation of source component references, scheduling and bounded secondary motion."""
from pathlib import Path
from collections import Counter
import math, re, json, hashlib, csv, sys
import tree_sitter as ts, tree_sitter_c_sharp as cs
here=Path(__file__).resolve().parent
assets=here.parents[1]/'recreation/Recovered/Assets'
code=assets/'Restored'
def read(p):return p.read_text(encoding='utf-8-sig')
files=[code/(n+'.cs') for n in ('GearActorRig','GearLab','GearLabActions','GearLabFitMotion','GearMotion','SourceWardrobe','SourceWardrobePhysics','Decrypted/DynamicBone')]
files.append(assets/'Editor/GearActorImporter.cs')
files.extend([assets/'Editor/GearMeshImporter.cs',code/'SourceWardrobeBake.cs'])
parser=ts.Parser(ts.Language(cs.language()))
for p in files:
    if p.name!='DynamicBone.cs':
        assert not parser.parse(p.read_bytes()).root_node.has_error,p
        continue
    # In LateUpdate the #endif lies between else and its block.
    # Parse both Unity preprocessor paths, including the complete method.
    for threaded in (False,True):
        lines=[];enabled=True
        for line in read(p).splitlines():
            if line.startswith('#if '):
                enabled={'UNITY_5_3_OR_NEWER':True,'!UNITY_5_4_OR_NEWER':False,
                         'ENABLE_MULTITHREAD':threaded,'UNITY_WEBGL':not threaded}[line.split()[1]]
            elif line.startswith('#else'):enabled=not enabled
            elif line.startswith('#endif'):enabled=True
            elif enabled:lines.append(line)
        assert not parser.parse('\n'.join(lines).encode()).root_node.has_error,(p,threaded)
print('C# syntax:',len(files),'scripts')
actor=json.loads(read(assets/'Resources/GearActors/Manaka.gearactor'))
prefab=assets.parent/actor['player']
blocks={q.splitlines()[0].split('&')[1]:q for q in read(prefab).split('--- !u!')[1:]}
body=next(q for q in blocks.values() if '50d6063ef7ae8ff4892ddbf5bfac058e' in q and '  m_Bones:' in q)
def refs(text):return re.findall(r'fileID: (\d+)',text)
bones=refs(body.split('  m_Bones:')[1].split('  m_BlendShapeWeights:')[0])
assert len(bones)==78
def name(t):return re.search('  m_Name: (.*)',blocks[refs(blocks[t].split('m_GameObject:')[1])[0]])[1]
catalog=json.loads(read(assets/'StreamingAssets/HypnoWorker/catalog.json'))
for j in (59,62):
    chain=bones[j:j+3]
    assert list(map(name,chain))==catalog['bones'][j:j+3]
    comp,=[q for q in blocks.values() if '905d812fdcfac0b284dc07ceaad98046' in q and 'm_Root: {fileID: '+bones[j]+'}' in q]
    assert 'm_Gravity: {x: 0, y: 0, z: 0}' in comp and 'm_Force: {x: 0, y: 0, z: 0}' in comp
    for field,value in dict(Enabled=1,UpdateMode=1,UpdateRate=50,Damping=.085,Elasticity=.06,Stiffness=.319,Inert=0,BlendWeight=1,Colliders='[]',Roots='[]',DistantDisable=0).items():
        assert '  m_'+field+': '+str(value)+'\n' in comp
    excluded=refs(comp.split('m_Exclusions:')[1].split('m_FreezeAxis:')[0])
    for parent,child in zip(chain,chain[1:]):
        assert child not in excluded and 'm_Father: {fileID: '+parent+'}' in blocks[child]
        assert [c for c in refs(blocks[parent].split('m_Children:')[1].split('m_Father:')[0]) if c not in excluded]==[child]
    print(j,' -> '.join(map(name,chain)),'50 Hz; damping .085, elasticity .06, stiffness .319')
imp=read(assets/'Editor/GearActorImporter.cs').split('var palette=body.bones;')[1].split('rig.joints=nodes.ToArray()')[0]
for s in ['d.m_Root==palette[first]','EditorUtility.CopySerialized(src,dst)','dst.enabled=false','dst.m_Root=chain[0]','!chain.Contains(child)']:assert s in imp
assert 'Copy(' not in imp and 'AddComponent<Transform>' not in imp
lab=read(code/'GearLab.cs').split('void LateUpdate()')[1]
order=['missions.FollowPlayer','AnimateAction(','Wardrobe.SyncActor()','Wardrobe.UpdateActionDynamics','Wardrobe.UpdateFabric']
assert sorted(order,key=lab.index)==order
fit=read(code/'GearLabFitMotion.cs')
for s in ['if(walking){resetParticles=true;return;}','solver.StepPreview(MotionHeld?0:dt,reset)','SupportChest(Solved(0)','SupportChest(fitLinks[0].Swing','mean,.65f','1.5f,4f','.75f,2f']:assert s in fit
assert fit.index('SampleLoad(point,')<fit.index('if(walking)')<fit.index('solver.StepPreview(')
assert 'chain[0].parent.gameObject.AddComponent<DynamicBone>()' in imp
assert 'rig.gameObject.AddComponent<DynamicBone>()' not in imp
parents=[refs(blocks[bones[i]].split('m_Father:')[1])[0] for i in (59,62)]
assert len(set(parents))==2 and all(name(t).startswith('BreastRotate') for t in parents)
frames={refs(blocks[t].split('m_Father:')[1])[0] for t in parents}
assert len(frames)==1 and name(frames.pop())=='Chest'
for s in ['ApplyLoad(body,weight)','ApplyLoad(skin,weight)','EnsureFigure();','const float ChestTravel=.014f;',
          'chest.TransformPoint(motionRig.chestPoint)','chest.rotation*motionRig.chestBasis',
          'Mathf.InverseLerp(.06f,.97f','fitted ? .72f : .90f','205f*(target-ChestMotion)-16f*loadSpeed',
          'Vector3.ClampMagnitude(dv,.55f)*(fitted ? .58f : .78f)','else if(!MotionHeld && dt>0',
          'Pair(channel,weight.z)','Pair(channel+2,weight.y)','Pair(channel+4,weight.x)']:assert s in fit,s
bake=read(code/'SourceWardrobeBake.cs')
assert bake.index('Pair(ChestChannel)')<bake.index('Pair("ChestLift")')<bake.index('Pair("ChestSide")')
assert 'new Vector3(0,-ChestTravel*Mathf.Clamp01(delta[i].y/.017f),0)' in bake
assert 'Zone(p.z,.865f,.932f,1.004f,1.081f)*Rise(Mathf.Abs(p.x),.134f,.085f)*Rise(p.y,.01f,-.045f)' in bake
assert 'ScriptedImporter(4,"gearpart"' in read(assets/'Editor/GearMeshImporter.cs')
assert 'ScriptedImporter(5,"gearactor"' in read(assets/'Editor/GearActorImporter.cs')
assert 'float support=1f-.5f*ChestLoad;' in fit
# Replay measured RootT.y key values as an upright displacement input.
# This tests the spring against a real timing curve, not a Humanoid retarget.
import numpy as np
walk=read(assets/'AnimationClip/Female_Walk_Forward.anim')
curve=walk.split('attribute: RootT.y')[0].rsplit('m_Curve:',1)[1]
keys=np.array(re.findall(r'time: (.+)\s+value: (.+)',curve),float)
assert len(keys)>=3 and np.ptp(keys[:,1])>.02
def simulate(point,pitch,fps,gain=.72):
    dt=1/fps;steps=math.ceil(dt*120);h=dt/steps
    vel=np.diff(point,axis=0)*fps
    angle=np.radians(pitch)
    tilt=np.clip((np.sin(angle)-.06)/.91,0,1)
    target=.014*gain*tilt**2*(3-2*tilt)
    output=np.zeros_like(point)
    output[0,2]=target[0]
    speed=np.zeros(3)
    for i in range(1,len(point)):
        if i>1:
            a=angle[i];c,s=math.cos(a),math.sin(a)
            x,y,z=vel[i-1]-vel[i-2]
            dv=np.array([x,c*y+s*z,-s*y+c*z])
            speed-=dv*min(1,.55/max(np.linalg.norm(dv),1e-10))*(.58 if gain==.72 else .78)
        x=output[i-1].copy()
        for _ in range(steps):
            speed+=(205*(np.array([0,0,target[i]])-x)-16*speed)*h
            v=x+speed*h
            x=np.clip(v,[-.009,-.014,-.005],[.009,.014,.014]);speed[v!=x]=0
        output[i]=x
    assert np.isfinite(output).all()
    return output*1000
for fps in (24,30,50,60,90,120,144,240):
    times=np.arange(0,4,1/fps)
    rest=np.zeros((len(times),3));flat=np.zeros_like(times)
    assert not simulate(rest,flat,fps).any()
    walk=rest.copy();walk[:,1]=np.interp(times,keys[:,0],keys[:,1])
    lift=simulate(walk,flat,fps)
    assert np.ptp(lift[:,1])>3 and not lift[:,[0,2]].any() and np.linalg.norm(lift[-1])<.01
    # Turn in place about a stationary torso pivot. Sample a point on the front.
    yaw=.26*np.sin(times*2*np.pi*1.5)
    point=.12*np.stack([np.sin(yaw),flat,np.cos(yaw)],1)
    lateral=simulate(point,flat,fps)
    assert np.ptp(lateral[:,0])>5
    for gain in (.72,.90):
        pitch=78*np.clip(np.minimum(times*2,6-2*times),0,1)
        out=simulate(rest,pitch,fps,gain)
        assert abs(out[2*fps,2]-14*gain)<.01 and np.linalg.norm(out[-1])<.01
        bounce=rest.copy();bounce[:,1]=.024*np.sin(times*4*np.pi)
        held=simulate(bounce,flat+78,fps,gain)
        assert np.ptp(held[fps:,2])>3
    print('%3d Hz: upright walk input %.2f mm lift range; in-place turn %.2f mm side range; lean and recovery OK'%(fps,np.ptp(lift[:,1]),np.ptp(lateral[:,0])))
print('Static spring estimates at full coverage. No runtime motion capture.')
assert 'input.Set' not in fit and 'input.localRotation=' not in fit
solver=read(code/'Decrypted/DynamicBone.cs').split('internal void StepPreview')[1].split('void FixedUpdate')[0]
assert 'if (enabled || !m_Root' in solver and solver.index('InitTransforms();')<solver.index('Prepare();')<solver.index('UpdateParticles();')<solver.index('ApplyParticlesToTransforms();')
assert read(code/'GearMotion.cs').count('seekDynamics=true;')==3
fabric=read(code/'SourceWardrobePhysics.cs')
for s in ['joint.rotation*Quaternion.Inverse(rotation)','dt>.1f','stage.MotionHeld','stage.ResetDrape','300f,19f','420f,27f','skin.forceRenderingOff']:assert s in fabric
print('Playback, final pose, shared bone support, fabric scheduling, pause/seek and movement handover OK')
# Model the bounded scalar components with a stationary root and oscillating torso.
for fps in (24,30,50,60,90,120,144,240):
    for k,d in [(300,19),(420,27)]:
        dt=1/fps;N=math.ceil(100*dt);h=dt/N
        x=v=peak=last=0
        for frame in range(1,fps*4+1):
            angle=18*math.sin(4*math.pi*frame*dt) if frame<=2*fps else 0
            target=min(.85,max(-.85,-(angle-last)*.0013/dt));last=angle
            for _ in range(N):
                v+=(k*(target-x)-d*v)*h;x=min(1,max(-1,x+v*h))
            peak=max(peak,abs(x))
            if frame==2*fps:assert abs(x)>.005
        assert .1<peak<=1 and abs(x)<1e-5
print('Fixed-root twist response and decay OK, 24-240 fps, both spring profiles')
sys.path.insert(0,str(here.parent/'gear-prefabs'))
import wardrobe as gear
gear.collect()
panels=[r for r in gear.recipes.values() if r.get('fabric') and r.get('local')]
assert all(not r.get('floor') and not r.get('controls') and not r.get('tracks') for r in panels)
assert {r['fabric'] for r in panels}=={'Shirt','Coat','Skirt','Outfit'}
print('Local panel candidates before height and contact filters:',dict(Counter(r['fabric'] for r in panels)))
print('No Unity compilation or runtime test. No image-based acceptance.')
with (here/'action-manifest.csv').open('w',encoding='utf-8-sig',newline='') as f:
    out=csv.writer(f);out.writerow(['file','sha256'])
    for p in files+[prefab,assets/'Resources/GearActors/Manaka.gearactor',assets/'Resources/GearActors/Figure.gearactor']:
        out.writerow([p.relative_to(assets).as_posix(),hashlib.sha256(p.read_bytes()).hexdigest()])
