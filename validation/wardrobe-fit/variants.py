# Run from the main project's validation/wardrobe-fit folder. All generation is data-only.
import os,sys,struct
from pathlib import Path
Z=Path.cwd()
which=sys.argv[1]
assert which in ('Roxanne','HypnoWorker')
rox=which=='Roxanne'
src=Z.parents[1].parent/which.lower()
sys.path.insert(0,str(src/'analysis'))
os.chdir(src)
from geo import *
import hashlib
package=Z/'options'/which
package.mkdir(exist_ok=True,parents=True)
catalog=json.loads((target/'StreamingAssets'/which/'catalog.json').read_text(encoding='utf-8-sig'))
bodyKey,faceKey=('452046','451648') if rox else ('189607','192133')
bodyRef=rs[int(bodyKey)]
faceRef=rs[int(faceKey)]
if rox:db['Library/unity default resources']=load('Resources/unity default resources')
roster={p:i for i in catalog['items'] for p in i['parts']}
hero=d['gid']
modelKeys={'skin':bodyRef,'face':faceRef}
def xyz(x):return [x.x,x.y,x.z]
def anc(i):
 while i and i!=hero:
    yield i
    i=ns[i]['p']
def nodepath(i):return '/'.join(ns[x]['name'] for x in reversed(list(anc(i))))
def toName(v):
 if not rox:v=v.replace('.L','_L').replace('.R','_R')
 n=normname(v)
 if n not in names and n.startswith('Breast') and n.endswith('.002'):n=n[:-1]+'1'
 return n
core={x for t in bodyRef['bones'] if t for x in anc(goid(t))}
sortedJoints=sorted(core,key=lambda i:(len(list(anc(i))),i))
indices={j:i for i,j in enumerate(sortedJoints)}
alias={}
jointTable=[]
for g in sortedJoints:
 q=ns[g]
 n=toName(q['name'])
 drive=n if n in names and n not in alias else ''
 if drive:alias[drive]=indices[g]
 jointTable.append(dict(name=q['name'],parent=indices.get(q['p'],-1),drive=drive,pos=q['pos'],rot=q['r'],scale=q['s']))
assert all(n in alias for n in ['Hips','Spine','Chest','Head','Neck','Hand_L','Hand_R','Foot_L','Foot_R'])
def ancestor(go):
 for g in anc(go):
    if g in indices:return indices[g]
    n=toName(ns[g]['name'])
    if n in alias:return alias[n]
 return alias['Hips']
def anchor(t):
 return G(sortedJoints[alias[t]])[:3,3]
if not rox:
 ex=src
 def otherWarp():
    table={normname(jname(t)):tt(t)[:3,3] for t in ex['render']['190191']['bones'] if t}
    anchors=['Hips','Chest','Spine','Neck','Head']+[a+'_'+side for side in 'LR' for a in ['Shoulder','UpperArm','LowerArm','Hand','Foot','Toe','UpperLeg','LowerLeg','IndexDistal','LittleDistal']]
    common=[a for a in anchors if a in alias and a in table]
    a=np.stack([table[x] for x in common]);b=np.stack([anchor(x) for x in common])
    def dist(v):return np.linalg.norm(v[:,None,:]-a[None,:,:],axis=2)
    aff=np.c_[np.ones(len(a)),a]
    sol=np.linalg.solve(np.block([[dist(a)-np.eye(len(a))*.002,aff],[aff.T,np.zeros((4,4))]]),np.vstack([b,np.zeros((4,3))]))
    return lambda x:np.c_[dist(x),np.ones(len(x)),x]@sol
 warp=otherWarp()
props={}
def lanes(a,n,dtype):
    if not a:return np.zeros((n,4),dtype)
    try:arr=np.asarray(a,dtype=dtype)
    except ValueError:arr=np.array([(list(t)+[0]*4)[:4] for t in a],dtype=dtype)
    if arr.shape[1]<4:arr=np.pad(arr,((0,0),(0,4-arr.shape[1])))
    assert arr.shape==(n,4)
    return arr
def p4(x):return struct.pack('<i',x)

def convert(k,r):
 go=r['go'];it=roster.get(k,{'slot':'default','group':'default'})
 m=lookup(r['mesh']).read()
 if m.m_StreamData and m.m_StreamData.path:
    z=m.m_StreamData
    with (base/z.path).open('rb') as fh:
        fh.seek(z.offset);m.m_VertexData.m_DataSize=fh.read(z.size)
    z.path=''
 h=MeshHandler(m);h.process()
 pos=np.array(h.m_Vertices,dtype=float);n=len(pos)
 uv=np.array(h.m_UV0,dtype='<f4')[:,:2] if h.m_UV0 else np.zeros((n,2),'<f4')
 faces=[np.asarray(t,dtype='<i4').reshape(-1) for t in h.get_triangles()]
 assert n and faces and all(len(t)%3==0 and (not len(t) or t.min()>=0 and t.max()<n) for t in faces)
 bones=r['bones'];binds=bind(m)
 bi=lanes(h.m_BoneIndices,n,int);bw=lanes(h.m_BoneWeights,n,float)
 if bones:
    assert len(binds)==len(bones) and bi.max()<len(bones)
    mats=np.stack([tt(t)@bb if goid(t) else G(go) for t,bb in zip(bones,binds)])
    if not bw.any() and (len(bones)==1 or h.m_BoneIndices):bw[:,0]=1
    bw=np.clip(bw,0,1);sums=bw.sum(1);bw/=np.maximum(sums[:,None],.000001)
    xform=np.zeros((n,3,4))
    for col in range(4):xform+=mats[bi[:,col],:3,:]*bw[:,col,None,None]
    xform[sums==0]=G(go)[:3]
    bi=np.array([ancestor(goid(t) or go) for t in bones])[bi]
    bi[sums==0,0]=ancestor(go);bw[sums==0,0]=1
 else:
    xform=np.broadcast_to(G(go)[:3],(n,3,4))
    bi[:]=ancestor(go);bw[:]=0;bw[:,0]=1
 def rot(a):return np.einsum('ijk,ik->ij',xform[:,:,:3],a)
 pos=rot(pos)+xform[:,:,3]
 deltaDict={};default=[]
 for ci,ch in enumerate(m.m_Shapes.channels):
    key=ch.name.strip()
    amt=r['weights'][ci] if ci<len(r['weights']) else 0
    keep=(k=='face' and key in ('vrc.blink','eye_close','jawOpen','mouth_a_1')) or (k=='skin' and key in ('Foot_heel_deep','Foot_heel','Foot_heel2')) or (it['slot']=='Stockings' and 'heel' in key.lower())
    if k=='skin' and key.startswith('Shrink_'):amt=0
    if re.search('breast|bust|bra\)',key,re.I) and not rox:
        keep=True
        amt=0
    if k not in modelKeys and re.search('shrink|shurink',key,re.I):amt=0
    if amt:default.append((key,amt))
    if not (amt or keep) or not ch.frameCount:continue
    idx=ch.frameIndex
    step=m.m_Shapes.shapes[idx]
    delta=np.zeros((n,3))
    for vt in m.m_Shapes.vertices[step.firstVertex:step.firstVertex+step.vertexCount]:
        delta[vt.index]=xyz(vt.vertex)
    delta=rot(delta)*(100/(m.m_Shapes.fullWeights[idx] or 100))
    if keep:
        label={'vrc.blink':'eye_close','jawOpen':'mouth_a','mouth_a_1':'mouth_a'}.get(key,key)
        if label not in deltaDict or label==key:deltaDict[label]=delta.astype('<f4')
    elif amt:pos+=delta*amt*.01
 if not rox and k not in modelKeys:
    if int(k[1:]) in nurse:pos=warp(pos)
    if it['group']=='特殊道具':
        side='L' if it['slot']=='HandL' else 'R'
        hand=anchor('Hand_'+side);grip=(hand+anchor('MiddleProximal_'+side))*.5
        center=props.setdefault(it['key'],(pos.max(0)+pos.min(0))*.5)
        pos=grip+(pos-center)*(.1 if it['name'] in ('Lotion','Vibe') else 1.)
        bi[:]=alias['Hand_'+side];bw[:]=0;bw[:,0]=1
 for j in range(1,4):
    for i in range(j):
        eq=bi[:,i]==bi[:,j];bw[eq,i]+=bw[eq,j];bw[eq,j]=0
 order=np.argsort(-bw,axis=1);bi=np.take_along_axis(bi,order,axis=1);bw=np.take_along_axis(bw,order,axis=1)
 assert np.allclose(bw.sum(1),1) and bi.max()<len(indices) and np.isfinite(pos).all()
 bi[bw<=0]=bi[:,[0]].repeat(4,axis=1)[bw<=0]
 palette,bi=np.unique(bi.ravel(),return_inverse=True)
 assert len(palette)<=256,(k,len(palette))
 raw=p4(n)+pos.astype('<f4').tobytes()+uv.tobytes()+bi.astype('u1').tobytes()+bw.astype('<f4').tobytes()+p4(len(faces))+b''.join(p4(len(t))+t.tobytes() for t in faces)
 return raw,palette.tolist(),deltaDict,default,len(faces),n,pos
heelMap={0:100,1:60.1,4:90.4,5:54.8,6:54.8,9:34,10:100,11:100,12:100,13:100,19:34,20:100,21:50}
heroHair='Base_Hair' if rox else 'wolf'
hair=next(it for it in catalog['items'] if it['slot']=='Hair' and it['name']==heroHair)
meta=dict(title='Roxi' if rox else 'Emma',joints=jointTable,parts=[],starter=['Shirt0','Skirt0'] if rox else ['piece_188932','piece_192313'],hair=hair['key'],heels=[dict(key='Shoes'+str(j),value=v) for j,v in heelMap.items()] if rox else [])
valid={q['id']:q for q in catalog['meshes'] if not roster[q['id']]['floor']}
items=list(modelKeys.items())+[(k,pr[k]) for k in valid]
outrows=[]
with (package/'meshes.rxb').open('wb') as f,(package/'shapes.rxb').open('wb') as shapes:
 for index,(k,r) in enumerate(items):
    if index%60==0:print(index,k,f.tell()//1048576,flush=True)
    try:raw,palette,delta,default,sub,n,pos=convert(k,r)
    except:print('failed',k,ns[r['go']]['name'],flush=True);raise
    mats=list(valid[k]['mats'] if k in valid else r['mats'])
    while len(mats)<sub:mats.append(mats[-1])
    shapesInfo=[]
    for key,v in delta.items():
        shapesInfo.append(dict(name=key,offset=shapes.tell()));shapes.write(v.tobytes())
    part=dict(id=k,offset=f.tell(),length=len(raw),mats=mats,palette=palette,shapes=shapesInfo)
    f.write(raw);meta['parts'].append(part)
    outrows.append([k,r['mesh'],ns[r['go']]['name'],n,len(palette),len(default),str(default),*pos.min(0).round(5),*pos.max(0).round(5),hashlib.sha256(raw).hexdigest()])
(package/'rig.json').write_text(json.dumps(meta,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
with (Z/(which+'-variants.csv')).open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['id','mesh','name','verts','joints','baked','defaults','x0','y0','z0','x1','y1','z1','sha256']);w.writerows(outrows)
print('done',which,len(meta['parts']),len(jointTable),len(alias),flush=True)


