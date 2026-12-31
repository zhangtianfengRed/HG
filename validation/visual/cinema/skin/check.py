"""Offline diffuse estimates at the player's submesh UV centroids. No Unity or post-processing."""
from pathlib import Path
import numpy as np, re
from PIL import Image
here=Path(__file__).resolve().parent
root=here.parents[3]
assets=root/'recreation/Recovered/Assets'
trial=assets/'zzz-externalencryptasset/trial'
def sample(mesh,slot,texture):
    path=trial/'selestia'/(mesh+'.asset')
    data=path.read_bytes()
    head,body=data[:2500].decode(),data[data.index(b'  m_IndexFormat:'):].decode()
    off,n=map(int,re.findall(r'firstByte: (\d+)\s+indexCount: (\d+)',head)[slot])
    assert 'm_IndexFormat: 0' in body
    index=np.frombuffer(bytes.fromhex(re.search(r'm_IndexBuffer: (\w+)',body)[1]),'<u2',count=n,offset=off).reshape(-1,3)
    N=int(re.search(r'm_VertexCount: (\d+)',body)[1])
    raw=bytes.fromhex(re.search(r'_typelessdata: (\w+)',body)[1])
    uv=np.frombuffer(raw,'<f4',count=N*2,offset=(N*40+15)//16*16).reshape(-1,2)
    tex=np.asarray(Image.open(trial/texture).convert('RGB'))
    u,v=(uv[index].mean(axis=1)%1).T
    rgb=tex[((1-v)*len(tex)).astype(int)%len(tex),(u*tex.shape[1]).astype(int)%tex.shape[1]]
    return rgb

player=(trial.parent/'Player.prefab').read_text(encoding='utf8')
shader=assets.parent/'Packages/jp.lilxyzw.liltoon/Shader'
form=(shader/'Includes/GearLabForm.hlsl').read_text()
old=(here/'before/GearLabForm.hlsl').read_text()
def guid(p):
    return re.search(r'guid: (\w+)',Path(str(p)+'.meta').read_text())[1]
assert 'm_ActiveColorSpace: 0' in (assets.parent/'ProjectSettings/ProjectSettings.asset').read_text()
assert 'float warmth = level*pale' in form
assert 'float key = lerp(0.90,0.68,warmth)' in form and 'bounce),0.90,lit)' in old
assert 'skin+0.50*face+0.68*fabric' in form and 'level*(0.54*skin+0.28*face)' in form
assert '0.150,-0.050,0.008' in form and '0.220,-0.050,-0.104' in form
assert old[old.index('float GearLabFold'):old.index('float shape = level')] == form[form.index('float GearLabFold'):form.index('float shape = level')]
assert old[old.index('float visibility ='):] == form[form.index('float visibility ='):]
assert 'fd.col.a' not in form
def smooth(lo,hi,x):
    t=np.clip((x-lo)/(hi-lo),0,1)
    return t*t*(3-2*t)

def estimate(rgb,face,level,side,legacy=False):
    # Same fully visible, front-facing input for the two materials.
    c=rgb/255.
    base=c*(c*(c*.305306011+.682171111)+.012522878)
    w=0 if legacy else level*smooth(.32,.86,np.minimum(base[:,1:2],base[:,2:3]))
    shape=level*((0 if legacy else .5) if face else 1)
    x=side+.28*face
    f=.18+.15*face-.058*shape
    cel=smooth(.15-f,.15+f,x-.31*shape)
    broad=smooth(-.48,.80,x-.54*.31*shape)
    lit=broad+(cel-broad)*(.44+.22*shape)
    if not legacy: lit+=(smooth(.16,.86,lit)-lit)*level*(.28 if face else .54)
    bounce=smooth(-.82,-.06,x-.50*.31*shape)
    shade=((.53-.24*level)*(1-bounce)+(.64-.288*level)*bounce)*(1-.12*w)
    energy=base*(shade*(1-lit)+(.9-.22*w)*lit)
    hue=np.array([.348,-.096,-.075])*(1-lit)+np.array([.061,-.01,-.075])*lit
    hue=hue+w*(np.array([.15,-.05,.008])*(1-lit)+np.array([.22,-.05,-.104])*lit)
    weights=np.array([.2126,.7152,.0722])
    budget=np.minimum(energy@weights,3*energy[:,1:].min(1))
    energy=energy+budget[:,None]*(hue-np.sum(hue*weights,axis=-1,keepdims=True))
    assert np.all(np.isfinite(energy)) and energy.min()>=0
    return 255*(.17*c+.83*np.clip(1.055*energy**(1/2.4)-.055,0,1))

key=[]
for mesh,slot,mat,tex in [
    ('Body.001',2,'manuka/materials/liltoon/Manuka_face 1.mat','eyetexture/nekonoteartworks/facetexture/ForFaceTexture.png'),
    ('Selestia_body',1,'selestia/materials/uts/Selestia_body.mat','selestia/texture/Selestia_body22.png')]:
    m=guid(trial/'selestia'/(mesh+'.asset'))
    block=next(b for b in player.split('--- !u!137 ') if 'm_Mesh: {fileID: 4300000, guid: '+m in b)
    assert re.findall(r'fileID: 2100000, guid: (\w+)',block)[slot]==guid(trial/mat)
    material=(trial/mat).read_text(encoding='utf8')
    assert guid(shader/'lts_o.shader') in material
    assert guid(trial/tex) in material.split('_MainTex:')[1].split('m_Scale:')[0]
    rgb=sample(mesh,slot,tex)
    face=slot==2
    # Select light, low-chroma samples by original RGB, never by the result.
    light=(rgb.min(1)>=225)&(rgb[:,0]>=rgb[:,1])&(rgb[:,0]>rgb[:,2])
    print(mesh,len(rgb),'triangle centroids,',light.sum(),'light samples')
    assert light.sum()>200
    def measure(level,legacy=False,side=1):
        return np.median(estimate(rgb,face,level,side,legacy)[light],axis=0)
    orig,standard,strong=measure(.90,True),measure(.60),measure(.90)
    assert orig[1]>standard[1]>strong[1] and orig[1]-strong[1]>16
    assert 20<strong[0]-strong[1]<46 and 3<strong[1]-strong[2]<22
    assert np.allclose(estimate(rgb,face,0,0),estimate(rgb,face,0,0,True))
    dark=rgb.min(1)<150
    if dark.any():assert np.allclose(estimate(rgb[dark],face,.9,1,True),estimate(rgb[dark],face,.9,1))
    key.append(strong)
    print('Key old90 / new60 / new90 / new90 shade',np.rint([orig,standard,strong,measure(.9,side=-.8)]).astype(int).tolist())
assert np.max(np.abs(key[0]-key[1]))<8
print('Same-light median face/body channel gap',np.round(np.abs(key[0]-key[1]),1).tolist())
print('Estimates only. No occlusion, original diffuse assumed equal to albedo, no gloss, emission, rim or grading.')
