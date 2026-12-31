"""Verify P14 source, fitted pack, state routing and estimated arm paths, without Unity."""
from pathlib import Path
import json, re, struct, yaml, numpy as np, UnityPy, hashlib
from bake import here, root, assets, folder, original, output, paths, states, records

def read(p): return p.read_text(encoding='utf-8-sig')
raw = root.parent/'hypnoworker/input/source.txt'
source = UnityPy.Environment().load_file(str(Path(read(raw).strip())/'HypnoWorker_Data/resources.assets'))
controller = source.objects[17672].read_typetree()
assert controller['m_Name']=='Stage'
base = controller['m_Controller']['m_StateMachineArray'][0]['data']['m_StateConstantArray']
routes = json.loads(read(folder.parent/'GearMotion/HypnoWorker.json'))['states']
for idx,children in states.items():
 s = base[idx]['data']
 assert not s['m_Mirror']
 nodes = s['m_BlendTreeConstantArray'][0]['data']['m_NodeArray']
 refs = [controller['m_AnimationClips'][n['data']['m_ClipID']] for n in nodes if n['data']['m_ClipID']<4294967295]
 assert children==[t['m_PathID'] for t in refs if not t['m_FileID']]
 assert children==[int(x['id'].split(':')[-1]) for x in routes if x['index']==idx and x['layer']==0 and x['origin']=='resources.assets:17672']
print('Stage 17672 layer 0 states 92-96 match:',states)
code = read(assets/'Restored/SourceWardrobe.cs')
block = code.split('if(local!=null && source=="HypnoWorker"){')[1].split('OpenShop();')[0]
assert 'if(Array.IndexOf(ids,clip.id)>=0)clip.file=file;' in code
call=block.split('UseArmFit("'+output.relative_to(folder).as_posix()+'"')[1].split(');')[0]
assert set(map(int,re.findall(r'"resources.assets:(\d+)"',call)))==set(paths)
catalog = json.loads(read(folder/'catalog.json'))['animations']
assert {int(c['id'].split(':')[1]):c['path'] for c in catalog if c['id'] in ['resources.assets:'+str(i) for i in paths]}==paths
before,after = [UnityPy.load(str(p)) for p in (original,output)]
assert set(after.container)==set(paths.values()) and not set(before.file.files).intersection(after.file.files)
bundle = next(o.read_typetree() for o in after.objects if o.type.name=='AssetBundle')
for path,entry in bundle['m_Container']:
 assert entry['asset']==bundle['m_PreloadTable'][entry['preloadIndex']]
 assert after.container[path].read().m_Name==before.container[path].read().m_Name
print('Unique CAB, preloads, catalog and local-only overrides OK')
avatarfile=assets/'zzz-externalencryptasset/trial/selestia/ManustiaAvatar.asset'
guid=re.search(r'guid: (\w+)',read(avatarfile.with_suffix('.asset.meta')))[1]
assert 'm_Avatar: {fileID: 9000000, guid: '+guid in read(assets/'zzz-externalencryptasset/Player.prefab')
avatar=yaml.safe_load('\n'.join(read(avatarfile).splitlines()[3:]))['Avatar']['m_Avatar']['m_Human']['data']
avatar['m_HumanBoneIndex']=np.frombuffer(bytes.fromhex(avatar['m_HumanBoneIndex']),'<i')

def axes(avatar,i):
 sk=avatar['m_Skeleton']['data']
 idx=avatar['m_HumanBoneIndex'][i]
 return sk['m_AxesArray'][sk['m_Node'][idx]['m_AxesId']]

# Approximate swing-twist FK in chest coordinates, before skinning and twist distribution.
# Hand marker is the middle finger base in the target skeleton.
def quat(q):
 x,y,z,w=np.array(q)/np.linalg.norm(q)
 d=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
 return np.eye(3)+2*w*d+2*d@d
def rv(v):
 a=np.linalg.norm(v)
 return quat([*np.multiply(v,np.sinc(a/(2*np.pi))/2),np.cos(a/2)])
def v(d):return np.array(list(d.values()))
def arm(avatar,vals,side):
 rot=np.eye(3)
 pts=[np.zeros(3)]
 for i,ms in zip(range(12+side,20,2),[(None,1,0),(4,3,2),(6,None,5),(None,8,7)]):
  k=axes(avatar,i)
  p=avatar['m_SkeletonPose']['data']['m_X'][avatar['m_HumanBoneIndex'][i]]
  pts.append(pts[-1]+rot@(v(p['t'])))
  vals0=np.array([0 if j==None else vals[j] for j in ms])
  x,y,z=v(k['m_Sgn'])*np.abs(vals0)*np.where(vals0>=0,v(k['m_Limit']['m_Max']),v(k['m_Limit']['m_Min']))
  swing=quat([0,np.tan(y/2),np.tan(z/2),1])
  twist=rv([x,0,0])
  m=swing@twist
  rot=rot@quat(v(k['m_PreQ']))@m@quat(v(k['m_PostQ'])).T
 hand=avatar['m_HumanBoneIndex'][18+side]
 assert avatar['m_Skeleton']['data']['m_Node'][hand+7]['m_ParentId']==hand
 pts.append(pts[-1]+rot@(v(avatar['m_SkeletonPose']['data']['m_X'][hand+7]['t'])))
 return np.array(pts[2:])

def curves(o):
 m=o['m_MuscleClip']
 data=m['m_Clip']['data']
 s=data['m_StreamedClip']
 buf=np.array(s['data'],dtype='<u4').tobytes()
 tr=[[] for _ in range(s['curveCount'])]
 for time,frame in records(buf):
  if 0<=time<=m['m_StopTime']:
   for idx,pos in frame.items(): tr[idx].append((time,*struct.unpack_from('<4f',buf,pos)))
 for x in data['m_ConstantClip']['data']: tr.append([(0,0,0,0,x)])
 assert all(tr)
 return [tr[j] for j in m['m_IndexArray'][79:97]],tr

def sample(track,t):
 t0,x,y,z,v=next((p for p in reversed(track) if p[0]<=t),track[0])
 u=max(t-t0,0)
 return ((x*u+y)*u+z)*u+v

def check(label,b,a):
 out=[]
 for x,y in zip(b,a):
  left=arm(avatar,x,0)
  l,r=arm(avatar,y,0),arm(avatar,y[9:],1)
  assert left[1,0]>0 and l[1,0]<l[0,0] and r[1,0]>r[0,0]
  assert l[2,0]<0<r[2,0] and l[3,0]<0<r[3,0]
  assert np.allclose(np.linalg.norm(np.diff(left[:3],axis=0),axis=1),np.linalg.norm(np.diff(l[:3],axis=0),axis=1))
  out.append((left[1,0],l[1,0],r[2,0]-l[2,0],r[3,0]-l[3,0]))
 mm=np.array(out)*1000
 print(label,len(out),' '.join('%.1f..%.1f'%(min(col),max(col)) for col in mm.T))

print('ID, samples, estimated mm: left elbow X before / after, wrist spacing, knuckle spacing')
samples={}
for id,path in paths.items():
 src=source.objects[id].read_typetree()
 assert src==before.container[path].read_typetree(),id
 dst=after.container[path].read_typetree()
 orig,all0=curves(src)
 fit,all1=curves(dst)
 m=src['m_MuscleClip']
 delta=dst['m_MuscleClip']['m_ValueArrayDelta']
 changed={m['m_IndexArray'][j] for j in [81,82,83,91]}
 assert {j for j,(a,b) in enumerate(zip(all0,all1)) if a!=b}==changed
 assert {j for j,(a,b) in enumerate(zip(m['m_ValueArrayDelta'],delta)) if a!=b}==changed
 for o in [src,dst]:
  del o['m_MuscleClip']['m_Clip'],o['m_MuscleClip']['m_ValueArrayDelta']
 assert src==dst
 samples[id]=[np.array([[sample(tr,t) for tr in tracks] for t in np.linspace(0,m['m_StopTime'],241)]) for tracks in [orig,fit]]
 old,new=samples[id]
 assert np.allclose(new[:,2:5],new[:,11:14]) and np.allclose(new[:,12],old[:,12]+.37,atol=1e-6)
 if m['m_LoopTime']: assert np.allclose(new[0],new[-1],atol=.0001)
 check(id,old,new)
for w in [.25,.5,.75]:
 check('blend'+str(w),*[a*(1-w)+b*w for a,b in zip(samples[13705],samples[13857])])
for p in [original,output,assets/'Restored/SourceWardrobe.cs']:
 print(p.relative_to(assets),hashlib.sha256(p.read_bytes()).hexdigest())
print('Original five clip trees match source. Only four upper arm channels changed. Static estimates, no Unity or visual verification.')
