from sm_inspect import *
import numpy as np
dst=Path('validation/BindProbe/Assets')
s=(dst/'SelekaTestRig.prefab').read_text(encoding='utf-8-sig')
objs={k:v for k,v in re.findall(r'--- !u!\d+ &(\d+)\n(.*?)(?=--- !u!|\Z)',s,re.S)}
def target_name(t):
    g=re.search(r'm_GameObject: \{fileID: (\d+)',objs[t])[1]
    return re.search(r'  m_Name: (.+)',objs[g])[1]
names=[target_name(x) for x in re.findall(r'fileID: (\d+)',s.split('  m_Bones:\n')[1].split('  m_BlendShapeWeights:')[0])]
m=(dst/'Body.asset').read_text().split('  m_BindPose:\n')[1].split('  m_BoneNameHashes:')[0]
poses=np.array(re.findall(r'e\d\d: (\S+)',m),dtype=float).reshape(-1,4,4)
assert len(names)==len(poses)
target=dict(zip(names,np.linalg.inv(poses)[:,:3,3]))
r=objects['level2:4269'].read()
srcnames=[p.read().m_GameObject.read().m_Name for p in r.m_Bones]
m=objects['sharedassets0.assets:443'].read()
sm=np.array([[getattr(b,f'e{i}{j}') for i in range(4) for j in range(4)] for b in m.m_BindPose],dtype=float).reshape(-1,4,4)
source=dict(zip(srcnames,np.linalg.inv(sm)[:,:3,3]))
print('source',len(srcnames),'target',len(names))
for who in (source,target):
    def distance(a,b):return np.linalg.norm(who[a]-who[b])
    ref=distance('Hips','Head')
    print('hips-head',ref)
    for a,b in [('UpperLeg_L','LowerLeg_L'),('LowerLeg_L','Foot_L'),('UpperLeg_L','UpperLeg_R'),('UpperArm_L','UpperArm_R'),('UpperArm_L','LowerArm_L'),('LowerArm_L','Hand_L')]:
        print(a,b,distance(a,b),distance(a,b)/ref)

