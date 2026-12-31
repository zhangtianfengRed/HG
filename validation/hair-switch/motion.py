"""Read the actual source vertices, rig poses, grouping and spring parameters offline."""
from pathlib import Path
import csv, json, re, sys, math
import numpy as np

here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'gear-prefabs'))
from actors import A,R,generate_actors,inputs
generate_actors(False)

def read(p):
    return json.loads(p.read_bytes())

def head_matrix(rig):
    matrices=[]
    for i,j in enumerate(rig['joints']):
        assert -1<=j['parent']<i
        x,y,z,w=j['rot']
        local=np.eye(4)
        local[:3,:3]=np.array([
            [1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
            [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
            [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])*np.array(j['scale'])
        local[:3,3]=j['pos']
        matrices.append(local if j['parent']<0 else matrices[j['parent']]@local)
    idx,=[i for i,j in enumerate(rig['joints']) if j.get('drive')=='Head']
    return idx,np.linalg.inv(matrices[idx])

def binds(text):
    table=text.split('  m_BindPose:\n')[1].split('  m_BoneNameHashes:')[0]
    data=np.array(re.findall(r'e\d\d: (\S+)',table),dtype=float).reshape(-1,4,4)
    assert len(data)==78
    return data

def step(x):
    u=np.clip(x,0,1)
    return u*u*(3-2*u)

stats=[]
def measure(name,v,b):
    q=v@b[:3,:3].T+b[:3,3]
    radius=np.linalg.norm(q[:,[0,2]],axis=1)
    free=step((.12-q[:,1])/.16)
    fall=step((.04-q[:,1])/.54)
    clear=step((radius-.06)/.12)
    amount=free*(.009+.048*fall)*(.22+.78*clear)
    assert np.isfinite(amount).all() and amount.max()<=.057001
    assert not np.any(amount[q[:,1]>=.12])
    stats.append((name,len(v),int((amount>=.00001).sum()),round(amount.max()*1000,3)))
    return amount.max()>=.00001

player=(A/'zzz-externalencryptasset/Player.prefab').read_text(encoding='utf-8-sig')
bone=player.split('&114181696918890351\n')[1].split('--- !')[0]
roots=re.findall(r'fileID: (\d+)',bone.split('m_Roots:')[1].split('m_UpdateRate')[0])
assert len(roots)==29 and all('--- !u!4 &'+r+'\n' in player for r in roots)
assert all(x in bone for x in ('m_Damping: 0.113','m_Inert: 0.835','m_UpdateRate: 50','m_Stiffness: 0.528'))
print('Default DynamicBone roots:',len(roots))
base=binds((R/'HypnoPreviewBody.asset').read_text())
rigs={}
for p,d in inputs.items():
    if 'rig' in d:
        rig=read(A.parent/d['rig'])
        rigs[d['rig']]=(*head_matrix(rig),{q['id']:q for q in rig['parts']})
    if 'groom' in d:assert (A.parent/d['groom']).stat().st_size==28+166608*4+56*44800*9
assert len(rigs)==23
meshes={p.read_text().split('guid: ')[1].splitlines()[0]:p.with_suffix('')
        for group in ('MissionsPlus','SelekaPack') for p in (R/group/'Meshes').glob('*.asset.meta')}
for p,d in inputs.items():
    if 'legacy' not in d:continue
    text=(A.parent/d['legacy']).read_text(encoding='utf-8-sig')
    mesh=meshes[re.search(r'garmentMesh: .*guid: (\w+)',text)[1]].read_text(encoding='utf-8-sig')
    assert 'm_IsReadable: 1' in mesh and d['headIndex']==4
    n=int(re.search(r'    m_VertexCount: (\d+)',mesh)[1])
    buf=bytes.fromhex(re.search('    _typelessdata: (.+)',mesh)[1])
    stride=sum(int(x)*4 for x in re.findall(r'- stream: 0\n      offset: \d+\n      format: 0\n      dimension: (\d+)',mesh))
    v=np.ndarray((n,3),'<f4',buf,strides=(stride,4))
    measure(p.stem,v,binds(mesh)[4])
print('Separate mission and previous NPC prefab inputs:',len(stats))
tested={}
def check_part(path):
    if path in tested:return tested[path]
    r=read(A.parent/path)
    if not r.get('hair'):return False
    part=r['part']
    if r.get('rigFile'):
        idx,b,parts=rigs[r['rigFile']]
        part=parts[part['id']]
    else:
        idx,b=4,base[4]
    assert idx==r['headIndex'] and not r.get('fabric')
    with (A.parent/next(x for x in r['files'] if x.endswith('meshes.rxb'))).open('rb') as f:
        f.seek(part['offset'])
        n=int.from_bytes(f.read(4),'little')
        v=np.fromfile(f,'<f4',n*3).reshape(n,3)
    tested[path]=measure(path,v,b)
    return tested[path]

styles=0
for source in ['HypnoWorker','LoveHotel','LoveRoom','NTRMaster','Roxanne','HypnoCast']:
    folder=R/'GearWear'/source
    keys=[it['key'] for it in read(A/'StreamingAssets'/source/'catalog.json')['items'] if it['slot']=='Hair']
    files=[p for key in keys for p in folder.glob('*/'+key+'.gearwear')]
    if source=='HypnoCast':files=list((folder/'Native').glob('*.gearwear'))
    for p in files:
        assert any([check_part(node['mesh']) for node in read(p)['parts']]),p
    styles+=len(files)
assert styles==54+15*2+21
print('Movable styles across modes including cast:',styles,'unique imported parts:',len(tested))
print('Vertex samples:',sum(x[1] for x in stats),'movable:',sum(x[2] for x in stats))
with (here/'parts.csv').open('w',encoding='utf-8-sig',newline='') as f:
    out=csv.writer(f)
    out.writerow(['part','vertices','movable','peak_channel_mm'])
    out.writerows(sorted(stats))

for length in (0,.5,1):
    peaks=[]
    for fps in (24,30,60,120,240):
        value=speed=peak=0
        steps=math.ceil(120/fps)
        h=1/(fps*steps)
        for frame in range(fps*2):
            goal=.8 if frame<fps//2 else 0
            for _ in range(steps):
                speed+=((goal-value)*(320-204*length)-speed*(22-10*length))*h
                value=max(-1,min(1,value+speed*h))
                peak=max(peak,abs(value))
        assert abs(value)<.001 and peak<=1
        peaks.append(peak)
    assert max(peaks)-min(peaks)<.025
    print('Length',length,'step peak at 24 to 240 fps:',round(min(peaks),4),round(max(peaks),4))
print('Static calculations only. No Unity import, playback or visual approval.')
