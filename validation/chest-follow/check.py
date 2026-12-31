"""Manaka-only. Compare the same surface samples across hypothetical dynamic poses."""
from pathlib import Path
import os,sys,numpy as np,re,json,csv,math
from embreex import rtcore_scene as rc
from embreex.mesh_construction import TriangleMesh
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'gear-prefabs'))
import wardrobe as gear
os.chdir(here.parent/'wardrobe-fit')
sys.path.insert(0,str(Path.cwd()))
import body as player
A=gear.A
R=gear.R
v,n,w,ids,t,m,bp=player.parse('Selestia_body')
v=player.current(v,m)
centers=np.linalg.inv(bp)[:,:3,3]
template=(R/'HypnoPreviewBody.asset').read_text()
ref=np.array(re.findall(r'e\d\d: (\S+)',template.split('  m_BindPose:\n')[1].split('  m_BoneNameHashes:')[0]),float).reshape(-1,4,4)
assert np.array_equal(ref,bp)
p=player.text(A/'zzz-externalencryptasset/Player.prefab')
block=next(q for q in p.split('--- !u!') if '50d6063ef7ae8ff4892ddbf5bfac058e' in q and '  m_Bones:' in q)
refs=re.findall('fileID: (\\d+)',block.split('  m_Bones:')[-1].split('  m_BlendShapeWeights:')[0])
for j,uid in [(59,'114132704615343179'),(62,'114735691894049987')]:
    root=p.split('&'+uid+'\n')[1].split('--- ')[0]
    assert 'm_Root: {fileID: '+refs[j]+'}' in root and 'm_BlendWeight: 1' in root
    assert 'm_Father: {fileID: '+refs[j]+'}' in p.split('&'+refs[j+1]+'\n')[1].split('--- ')[0]
code=player.text(A/'Restored/GearLabFitMotion.cs')
assert 'input.localRotation*Quaternion.Inverse(rest)' in code and 'output.SetLocalPositionAndRotation' in code
assert 'input.Set' not in code and 'mesh.vertices' not in code and 'mesh.boneWeights' not in code
assert '1.5f,4f' in code and '.75f,2f' in code and 'mean,.65f' in code
actions=player.text(A/'Restored/GearLabActions.cs')
assert 'tab==ManakaTab)Wardrobe.FitWalkingLayers()' in actions
assert actions.index('if(moving)MovePose();')<actions.index('Wardrobe.FitWalkingLayers()')
assert 'if(moving || stride>=0)' in actions
assert 'fitPalette={59,60,62,63}' in code
assert all('"' +player.bones[j]+'"' in code for j in (59,60,62,63))
assert 'skin.forceRenderingOff' in code and 'skin.enabled' in code and 'owner.pieces.TryGetValue' in code
assert 'FitWalkingPose(joints)' in code and 'GetBlendShapeIndex("Figure+0")' in code
assert 'input.localRotation=' not in code
assert 'BakeFigure(mesh)' in player.text(A/'Restored/SourceWardrobeBake.cs')
def cap(a,free,peak):
    q=max(0,abs(a)-free)
    return a if q==0 else np.sign(a)*(free+q*(peak-free)/(q+peak-free))
def rot(j,deg,axis):
    a=np.deg2rad(deg);c=np.cos(a);s=np.sin(a)
    r=np.eye(4);b=(axis+1)%3;d=(axis+2)%3
    r[b,b]=r[d,d]=c;r[b,d]=-s;r[d,b]=s
    r[:3,3]=centers[j]-r[:3,:3]@centers[j]
    return r
def pose(a,b,axis,limit,gain=1.):
    result={}
    for j,x in [(59,a),(62,b)]:
        y=-x*.6
        if limit:
            x=cap(.35*x+.65*(a+b)*.5,1.5,4)
            y=cap(y,.75,2)
        result[j]=rot(j,x*gain,axis)
        result[j+1]=result[j+2]=result[j]@rot(j+1,y*gain,axis)
    return result
def skin(p,i,w,mat):
    result=p.copy()
    for j,xf in mat.items():
        alpha=(w*(i==j)).sum(1)
        result+=alpha[:,None]*(p@(xf[:3,:3]-np.eye(3)).T+xf[:3,3])
    return result
def scene(points):
    s=rc.EmbreeScene()
    mesh=TriangleMesh(s,points.astype('f'),t.astype('i'))
    return s,mesh
def gap(s,x):
    start=x.astype('f');start[:,1]=-.35
    dirs=np.zeros_like(start);dirs[:,1]=1
    return s[0].run(start,dirs,output=1)['tfar']-.35-x[:,1]
rest=scene(v)
poses=[]
for a,b,axis in [(8,8,0),(-8,-8,0),(15,12,0),(-15,-12,0),(12,9,2),(-12,-9,2),(8,-8,2),(-8,8,2)]:
    pair=[]
    for limit in (False,True):
        mat=pose(a,b,axis,limit)
        pair.append((mat,scene(skin(v,ids,w,mat))))
    poses.append(pair)
motion='--motion' in sys.argv
lean='--lean' in sys.argv or motion
if lean:
    sys.path.insert(0,str(here.parent/'motion-fit'))
    import table
    contacts={key:(weights,shapes) for key,weights,shapes,_ in table.decode()}
    def coverage(points,shapes):
        field=table.figure(points)[:,0,1]
        for (j,k),delta in shapes.items():
            if k==0:field[j]=delta[1]
        f=np.clip(field/-.017,0,1)
        if not motion:return f
        x,y,z=points.T
        r=table.rise
        tangential=r(z,.865,.932)*r(z,1.081,1.004)*r(abs(x),.134,.085)*r(y,.01,-.045)
        return np.stack([tangential,f,tangential],1)
    def load(points,mask,amount):
        if motion:
            side,lift,front=amount
            return points+mask*np.array([side,-front,lift])
        moved=points.copy()
        moved[:,1]-=.014*amount*mask
        return moved
    poses=[]
    bodyMask=coverage(v,{})
    assert bodyMask.max()>.999 and bodyMask[v[:,2]>1.081].max()==0
    for pitch,swing in ([] if motion else [(30,0),(55,0),(75,0),(90,0),(75,-8),(75,8),(75,-15),(75,15)]):
        tilt=np.clip((np.sin(np.deg2rad(pitch))-.06)/.91,0,1)
        amount=tilt*tilt*(3-2*tilt)*.72
        pair=[]
        for q in (0,amount):
            mat=pose(swing,swing,0,True,1-.5*q)
            pair.append((mat,scene(skin(load(v,bodyMask,q),ids,w,mat)),q))
        poses.append(pair)
        print('Lean %d swing %d: peak %.2f mm in bind space'%(pitch,swing,14*amount))
    if motion:
        for sign in (1,-1):
            for side,lift,front,axis in [(0,.014,0,0),(.009,0,0,2),(0,0,.005,0),(.006,.008,.010,0)]:
                leanOffset=.010 if side and lift else 0
                offset=np.array([side*sign,lift*sign,front if leanOffset else front*sign])
                pair=[]
                for amount in (np.array([0.,0.,leanOffset]),offset):
                    mat=pose(sign*10,sign*10,axis,True,1-.5*min(1,np.linalg.norm(amount)/.014))
                    pair.append((mat,scene(skin(load(v,bodyMask,amount),ids,w,mat)),amount))
                poses.append(pair)
                print('Offset mm (side, lift, forward)',offset*1000)
def measure(x,i,weight,tri,key):
    box=(x[:,1]<-.062)&(abs(x[:,0])<.102)&(x[:,2]>.906)&(x[:,2]<1.034)
    tri=tri[box[tri].all(1)]
    if len(tri)==0:return
    tri=tri[::max(1,len(tri)//300)]
    use,tri=np.unique(tri,return_inverse=True)
    tri=tri.reshape(-1,3)
    if lean:
        corrected,shapes=contacts.get(key,({},{}))
        for idx,(indices,values) in corrected.items():
            i[idx]=indices;weight[idx]=values
        mask=coverage(x,shapes)[use]
    x=x[use];i=i[use];weight=weight[use]
    def samples(v):
        a,b,c=v[tri].transpose(1,0,2)
        return np.vstack([(a+b+c)/3,(a+b)/2,(b+c)/2,(a+c)/2])
    base=gap(rest,samples(x))
    valid=(base>.0001)&(base<.025)
    if valid.sum()<12:return
    count=np.zeros(2,int);depth=np.zeros(2)
    for pair in poses:
        for l,(mat,s,*extra) in enumerate(pair):
            points=load(x,mask,extra[0]) if lean else x
            d=gap(s,samples(skin(points,i,weight,mat)))[valid]
            count[l]+=int((d<-.0015).sum())
            depth[l]+=np.minimum(np.maximum(-d,0),.05).sum()
    return [int(valid.sum())*len(poses),*count,*np.round(depth*1000,3)]
gear.collect()
slots={'Shirt','Bra','Outfit','Coat','Swimsuit'}
room={}
cases=''
for line in player.text(A/'Restored/SourceWardrobeLocal.cs').split('switch(item.parts[0].Replace')[1].split('default:')[0].splitlines():
    cases+=line
    if 'return "' in line:
        for key in re.findall(r'case "(\d+)"',cases):room[key]=cases.split('return "')[1].split('"')[0]
        cases=''
rows=[];visited=set()
for src in gear.sources[:-1]:
    doc=gear.catalogs[src]
    assert all('case "' +slot+'"' in code for slot in slots)
    assert doc['bones']==player.bones
    for item in doc['localItems']:
        slot=item['slot']
        if src=='LoveRoom' and len(item['parts'])==1:slot=room.get(item['parts'][0].replace('_alt',''),slot)
        if slot not in slots:continue
        recipe=gear.recipes[gear.path(R/'GearWear'/src/'Local'/(gear.safe(item['key'])+'.gearwear'))]
        for node in recipe['parts']:
            key=node['mesh']
            if key in visited:continue
            visited.add(key)
            r=gear.recipes[key]
            assert r['local'] and not r['floor']
            root=gear.S/r['source']
            part=r['part']
            f=root/('Shop' if part['id'].startswith('hw:') else '')/'meshes.rxb'
            with f.open('rb') as stream:
                stream.seek(part['offset']);raw=stream.read(part['length'])
            x,uv,i,weight,tri=player.readmesh(raw,dict(part,offset=0))
            panel=r.get('panel')
            if panel or r.get('basis',{}).get('fit',-1)>=0:
                q=panel or r['basis'];n=q['n']
                file='follow.rxb' if panel else 'surface.rxb'
                with (root/'Appearance'/file).open('rb') as stream:
                    stream.seek(q['offset'] if panel else q['fit'])
                    x=np.fromfile(stream,'<f4',3*n).reshape(-1,3).astype(float)
                    i=np.fromfile(stream,'u1',4*n).reshape(-1,4)
                    weight=np.fromfile(stream,'<f4',4*n).reshape(-1,4)
            assert np.allclose(weight.sum(1),1,atol=.0001)
            z=x[:,2]
            if not ((abs(x[:,0])<.134)&(x[:,1]<-.029)&(z>.865)&(z<1.081)).any():continue
            result=measure(x,i,weight,tri,key)
            if result:
                assert not r['floor'] and r['local']
                assert all(m in gear.recipes for m in node['mats'])
                rows.append([src,item['name'],slot,node['id'],len(item.get('variants',[])),len(r.get('controls',[])),*result])
    print(src,'checked',len(rows),'cumulative',flush=True)
with (here/('motion/probes.csv' if motion else 'lean/probes.csv' if lean else 'probes.csv')).open('w',encoding='utf-8-sig',newline='') as f:
    out=csv.writer(f);out.writerow('source item slot part variants controls samples old_over_1.5mm new_over_1.5mm old_total_mm new_total_mm'.split());out.writerows(rows)
totals=np.array([r[-5:] for r in rows]).sum(0)
print('Parts',len(rows),'pose samples / before / after / aggregate depth mm',totals)
print('Regressions',[(r[0],r[3],r[-4],r[-3]) for r in rows if r[-3]>r[-4]])
if lean:
    assert len(rows)==329 and totals[0]==2071904
    assert totals[2]<=totals[1] and totals[4]<=totals[3] and all(r[-3]<=r[-4] for r in rows)
else:assert totals[2]<totals[1] and totals[4]<totals[3]
print('Geometry only. Includes transparent triangles. Original assets, openings, skin weights, states and materials unchanged.')
