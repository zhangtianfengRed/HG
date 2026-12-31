"""Offline camera-space reference checks. All distances in metres, Unity Y up."""
from pathlib import Path
import re, numpy as np

here=Path(__file__).resolve().parent
A=here.parents[2]/'recreation/Recovered/Assets'
stage=(A/'ManakaRendering/GearLabHouse.cs').read_text(encoding='utf8')
shader=(A/'Resources/shaders/GearLabInterior.shader').read_text()
radii=np.array([float(x.strip('f')) for x in re.search(r'Radii=\{(.*?)\}',stage)[1].split(',')])
links=[tuple(map(int,p)) for p in re.findall(r'SegmentFade\(ray,depth,_GearRoomPose\[(\d+)\],_GearRoomPose\[(\d+)\]',shader)]
assert len(radii)==11 and len(links)==10 and set(sum(links,()))==set(range(11))
assert 'near+.27f*(end-near)' in stage and 'near+.05f,.56f' in stage
assert 'smoothstep(0.015,0.16,rcp(p.z)-depth)' in shader
assert 'smoothstep(0.45,1.0,length(delta)/p.w)' in shader and 'smoothstep(0.0,0.09,' in shader

def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0.,1.)
    return t*t*(3-2*t)

# Representative joint positions for geometric tests, not sampled animations.
standing=np.array([[0,1.57,0],[0,1.23,0],[0,.85,0],[-.12,.45,0],[-.14,.10,0],
                   [.12,.45,0],[.14,.10,0],[-.34,1.13,0],[-.46,.88,0],[.34,1.13,0],[.46,.88,0]])
def basis(yaw,tilt):
    a,b=np.deg2rad([yaw,tilt])
    back=np.array([-np.sin(a)*np.cos(b),np.sin(b),np.cos(a)*np.cos(b)])
    right=np.array([-np.cos(a),0,-np.sin(a)])
    return np.array([right,np.cross(right,back),-back])

class Mask:
    def __init__(self,eye,axes,arm,actor):
        self.eye=eye
        self.axes=axes
        p=(actor-eye)@axes.T
        self.end=np.clip(.65*arm,.09,.56)
        self.start=.04+.27*(self.end-.04)
        self.floor=min(actor[[4,6],1].min()-.045,actor[:3,1].min()-.18)
        inv=np.divide(1,p[:,2],out=np.zeros(len(p)),where=p[:,2]>.04)
        self.pose=np.c_[p[:,:2]*inv[:,None],inv,radii*inv]
    def fade(self,ray,z):
        y=self.eye[1]+z*(ray@self.axes[:2,1]+self.axes[2,1])
        lens=1-smooth(self.start,self.end,z)
        strength=np.zeros(len(ray))
        for i,j in links:
            a,b=self.pose[[i,j]]
            if min(a[2],b[2])<=0:continue
            axis=b[:2]-a[:2]
            t=np.clip(((ray-a[:2])*axis).sum(1)/max(axis@axis,1e-8),0,1)
            p=a+t[:,None]*(b-a)
            d2=((ray-p[:,:2])**2).sum(1)/p[:,3]**2
            amount=(1-smooth(.45,1,np.sqrt(d2)))*smooth(.015,.16,1/p[:,2]-z)
            strength=np.maximum(strength,amount)
        return np.maximum(lens,strength*smooth(0,.09,y-self.floor))

def check_contours():
    import sliders
    assert 'smoothstep(0.003,0.018,gap)' in shader
    assert '0.18+0.60*ink+0.22*rim' in shader
    # Horizontal section through a door. Check the near side only, including
    # at grazing incidence where the depth gradient itself is not an edge.
    def contour(inv,w):
        span=np.arange(len(inv))
        span=np.minimum(np.minimum(span,span[::-1]),w)
        x=np.arange(len(inv))
        return smooth(.003,.018,(2*inv-inv[x-span]-inv[x+span])/inv**2)
    assert not contour(np.linspace(.1,4,600),2).any()
    step=np.r_[np.full(12,1.),np.full(12,.4)]
    ink=contour(step,1)
    rim=np.clip(contour(step,2)-ink,0,1)
    assert np.allclose((.18+.60*ink+.22*rim)[9:13],[.18,.40,.78,.18])
    count=0
    for comp,origin,rot,items in sliders.decode():
        along,up,across=rot.T
        x=np.linspace(-.42,.42,641)*comp['width']
        rays=across+x[:,None]*along/2
        eye=np.tile(origin+up*1.21-2*across,(len(x),1)).astype('f')
        for amount in (0,.5,1):
            scene=sliders.rc.EmbreeScene()
            verts=[]
            for j,(tri,home) in enumerate(items):
                pos=home.copy()
                if j:pos[0]+=amount*(comp['pocket']-home[0])
                verts.append((tri[:,:,:3]+pos)@rot.T+origin)
            v=np.concatenate(verts).reshape(-1,3).astype('f')
            mesh=sliders.TriangleMesh(scene,v,np.arange(len(v),dtype='i').reshape(-1,3))
            z=np.minimum(6,scene.run(eye,rays.astype('f'),output=1)['tfar'])
            lines=contour(1/z,1)
            covered=z<4
            if amount==0:assert covered.all()
            elif amount==1:assert not covered.any() and not lines.any()
            else:
                boundary=np.flatnonzero(covered & (~np.roll(covered,1) | ~np.roll(covered,-1)))
                boundary=boundary[(boundary>0)&(boundary<len(x)-1)]
                assert len(boundary) and (lines[boundary]>.99).all()
                assert not lines[~covered].any()
                count+=1
    assert count==9
    print('Sloped plane clear; surface/rim/ink opacity 18/40/78%; 9 doorways closed, half-open and open, moving edge on foreground only.')

def check():
    check_contours()
    from paint import preview
    scenes,_,_=preview.geometry()
    def hits(eye,dirs):
        origins=np.tile(eye,(len(dirs),1))+.04*dirs
        return .04+np.minimum.reduce([s.run(origins.astype('f'),dirs.astype('f'),output=1)['tfar'] for s,_,_ in scenes])
    poses=[standing,standing*[1,.68,1],standing[:,[0,2,1]]+[0,.63,-.8]]
    for actor in poses:
        axes=basis(0,5)
        eye=actor[2]-3.1*axes[2]
        m=Mask(eye,axes,3.1,actor)
        rays=m.pose[:,:2]
        z=1/m.pose[:,2]
        assert (m.fade(rays,z-.25)[:3]>.99).all()
        assert not m.fade(rays,np.full(len(z),z.max()+.1)).any()
    peripheral=np.tile([.55,.30],(64,1))
    alpha=m.fade(peripheral,np.linspace(.04,.70,64))
    assert alpha[0]==1 and alpha[-1]==0 and (np.diff(alpha)<=0).all() and ((alpha>0)&(alpha<1)).sum()>20
    assert m.fade(np.array([[0.,0.]]),np.array([1.]))[0]==1
    print('Standing, seated-height and horizontal proxies, foreground, background and peripheral lens fade OK.')
    total=past=clear=near=soft=0
    edge=np.mgrid[-.54:.54:11j,-.32:.32:11j].reshape(2,-1).T
    tangent=np.tan(np.deg2rad(19))
    for x,y,z,*_ in preview.marks[:7]:
        pt=np.array([x,y,z])
        for yaw in range(0,360,15):
            for tilt in (0,30,60):
                axes=basis(yaw,tilt)
                for arm in (.42,1.2,3.1,6.):
                    actor=standing+pt
                    center=actor[0] if arm<1 else pt+[0,.86,0]
                    eye=center-arm*axes[2]
                    m=Mask(eye,axes,arm,actor)
                    rays=m.pose[:3,:2]
                    visible=(m.pose[:3,2]>0)&(abs(rays[:,0])<tangent*16/9)&(abs(rays[:,1])<tangent)
                    rays=rays[visible]
                    hit=hits(eye,np.c_[rays,np.ones(len(rays))]@axes)
                    target=1/m.pose[:3,2][visible]
                    mask=m.fade(rays,hit)
                    front=hit<target-.16
                    assert np.all(mask[front]>.999),(pt,yaw,tilt,arm,hit,target,mask)
                    clear+=front.sum()
                    near+=(hit<m.end).sum()
                    # Independent grid includes the margins of each silhouette
                    # as well as objects near the lens, far from the subject.
                    zgrid=hits(eye,np.c_[edge,np.ones(len(edge))]@axes)
                    f=m.fade(edge,zgrid)
                    assert np.all(f[zgrid<=m.start]==1)
                    assert np.all(f[zgrid>max(m.end,1/m.pose[m.pose[:,2]>0,2].min())]==0)
                    soft+=((f>0)&(f<1)).sum()
                    past+=(hit>target).sum()
                    total+=1
    assert clear>0 and near>0 and past>0 and soft>0
    print(total,'fixed camera configurations over 7 rooms, 24 azimuths, 3 tilts, 4 distances.')
    print(clear,'foreground hits at maximum fade on head/chest/hips rays; near lens hits',near,'partial fades',soft,'beyond target',past)
    print('Static ray tests on shipped meshes. No Unity, shader execution or live animation.')
if __name__=='__main__':check()
