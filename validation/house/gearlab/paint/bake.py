"""Procedural surface authoring for the GearLab cutaway, using the house UV layout.
Run with validation/house and its deps on PYTHONPATH. No engine or source game required.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from surface import data, coords, swatches, rgb, furniture, SIZE, D, A, unit
import numpy as np
from PIL import Image
from embreex import rtcore_scene as rc
from embreex.mesh_construction import TriangleMesh

dest=A/'ManakaRendering/GearLabInteriorPaint.png'
folder=Path(__file__).resolve().parent
# Swatches in display RGB for the project's gamma renderer. Keep the values of
# timber, plaster and black metal separated even on the shadow side.
colors={c:np.array(list(v),'f') for c,v in rgb.items()}
for spec in """
plaster:ece2dd cream:fff1df ivory:f8e7d7 lime:f6ebe1 tile:abbdd1 black:302b41 iron:474052 ink:333249
cedar:ad7466 amber:c68c74 birch:e5b896 pine:d8aa93 walnut:875663 honey:e3a87f bark:734754 teak:916062
bronze:534051 smoke:755562 lightwood:d19a80 flash:93a2c0 slate:4e546f mat:d5cb9e border:647884
denim:598292 denimcloth:55618a linenGreen:89b9bd linenBlue:95aecf sea:398594 sagecloth:a3bdae
sage:96bbae tealcloth:79b8bc pillow:fff0e9 rose:dd8c92 blue:5871a1 tint:536481 sky:b2c5e1
creamcloth:ffdfc6 woven:dd946d shade:ffca88 shoji:ffd8aa jade:467669 leaf:80af75 fern:508371
""".split():
    key,val=spec.split(':');colors[key]=np.array(list(bytes.fromhex(val)),'f')
bright={'glowing','lamp','lit','shade','paper','view','window'}
def sat(x):return np.clip(x,0,1)
def sm(x):
    t=sat(x);return t*t*(3-2*t)
def mix(a,b,x):return a+(b-a)*x[...,None]
def smooth(a,times=1):
    for _ in range(times):
        b=np.pad(a,1,mode='edge')
        a=a*.36+.16*(b[:-2,1:-1]+b[2:,1:-1]+b[1:-1,:-2]+b[1:-1,2:])
    return a
def strip(x):return abs((x+.5)%1-.5)
def scene_geometry():
    T=[];isglass=[]
    for k,faces in data.items():
        if k.startswith('Garden/') or k in ('Roof/Gables','Roof/StandingSeams'):continue
        for c,v in faces:
            for tri in [v[:3]]+([[v[0],v[2],v[3]]] if len(v)==4 else []):
                T.append(tri);isglass.append(c in ('view','paper','window'))
    for V,I in furniture.values():
        T.extend(V[I,:3]);isglass.extend([False]*len(I))
    # Bake the stationary threshold, lintels and the return wall at the kitchen.
    # Sliding leaves must never leave a closed-door shadow across an open passage.
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
    import sliders
    for index,part in enumerate(sliders.parts()):
        if index%3:continue
        T.extend(part[:,:,[0,2,1]])
        isglass.extend([False]*len(part))
    scene=rc.EmbreeScene()
    mesh=TriangleMesh(scene,np.array(T,'f').reshape(-1,3),np.arange(len(T)*3,dtype='i').reshape(-1,3))
    return scene,mesh,np.array(isglass+[False])
def skyline(u,v):
    # Window-space panorama in metres, continuous across the sliding sash.
    def noise(a,b):
        x=np.floor(a);y=np.floor(b)
        def seed(i,j):return np.mod(np.sin(i*41.63+j*79.2)*757.51,1)
        fx=sm(a-x);fy=sm(b-y)
        return ((1-fx)*seed(x,y)+fx*seed(x+1,y))*(1-fy)+((1-fx)*seed(x,y+1)+fx*seed(x+1,y+1))*fy
    u=u.astype('d');v=v.astype('d')
    sky=mix(np.array([255,226,199]),np.array([85,161,225]),sm((v-.14)*1.19))
    cloud=noise(u*2,v*6)*.61+noise(u*5,v*13)*.26+noise(u*11,v*27)*.13
    level=cloud-.58+.12*np.sin(u*3)-.21*(v-.59)
    sky=mix(sky,np.array([246,244,255]),sm(level*17)*.82)
    sky+=sm((level-.11)*20)[...,None]*[8,9,0]
    # Layered ridges, a soft silhouette of the next street, tiled roofs and eaves.
    horizon=.38+.13*noise(u*2,0)+.046*noise(u*7,2)+.014*noise(u*22,3)
    sky=mix(sky,np.array([170,195,224]),sm((horizon-v)*88))
    for i in (0,1):
        a=u*(3.4-i*1.35)+i*.43
        index=np.floor(a)
        h=.285-i*.1+.133*noise(index*23,i)
        side=a-index
        ridge=h+np.minimum(np.minimum(side,1-side)*.39,.083)
        wall=mix(np.array([183,205,220]),np.array([253,225,200]),noise(index,3))
        panes=(strip(a*3)<.137)&(strip((h-v)*9-.51)<.211)
        wall-=panes[...,None]*[63,52,33]
        roof=mix(np.array([86,122,169]),np.array([183,157,163]),noise(index,7))
        wall=mix(wall,roof,sm((v-h)*230))
        wall+=sm(1-abs(v-ridge)*124)[...,None]*[44,46,41]
        sky=mix(sky,wall,sm((ridge-v)*180)*(.55+.25*i))
    pole=strip(u*.58-.34)
    cable=.554+.107*(.5-pole)**2*4
    sky-=((pole<.006)&(v<.721))[...,None]*[88,74,60]
    sky-=((pole<.039)&(abs(v-.69)<.005))[...,None]*[76,61,47]
    for off in (.0,.022,.085):
        sky-=sm((.006-abs(v-cable-off))*175)[...,None]*[68,61,50]
    # Leaf clusters break up the straight roof and sill lines.
    for i in (0,1):
        a=u+3*i
        leaf=noise(a*6,v*7)*.22+noise(a*15,v*18)*.093+noise(a*52,v*47)*.078
        branch=.19+.19*np.sin(2.7*a)+.107*np.sin(5.25*a)-i*.132
        mask=branch-v+leaf-.155
        green=mix(np.array([63,111,145]),np.array([140,197,165]),sm(.47+(leaf-.175)*8-mask*.74))
        green+=sm((leaf-.215)*29)[...,None]*[45,31,10]
        sky=mix(sky,green,sm(mask*83)*(.74+.22*i))
    d=strip((u-.58*v)*.69)
    sky+=((d<.104)*.52+(d<.043)*.3+(abs(d-.14)<.008)*.5)[...,None]*[40,38,26]
    sky=.82*sky+np.array([27,34,42])
    return sky
def bake():
    from space import expand,factor
    expand(data,furniture)
    sc,mesh,glass=scene_geometry()
    rng=np.random.default_rng(2019)
    atlas=np.zeros((SIZE,SIZE,4),'u1')
    for c,(x,y) in swatches.items():
        atlas[y-8:y+8,x-8:x+8]=[*colors[c],255 if c in bright else 126]
    # Several diffuse directions from the window openings, and one room light.
    rays=[unit(np.array(a,'f')) for a in [(-1,.34,.59),(-.46,-1,.61),(.31,1,.54),(1,-.36,.67)]]
    lamps=np.array([[-2.87,1.74,2.34],[-2.53,4.56,2.22],[2.78,1.28,2.32],[-.56,1.22,2.74],[2.7,5.66,2.83],
                    [-2.64,1.42,5.37],[-2.71,5.39,5.48],[2.71,1.51,5.51],[.32,5.86,5.72],[2.75,5.2,5.61]],'f')
    lamps[:,:2]*=factor
    artwork=np.array(Image.open(D/'KaedeAtlas.png'))
    for j,((k,i),(x,y,w,h)) in enumerate(coords.items()):
        if k.startswith('Garden/') or k in ('Roof/Gables','Roof/StandingSeams'):continue
        c,vs=data[k][i]
        p,a,_,b=np.array(vs,'f')
        e=a-p;f=b-p;L=np.linalg.norm(e);H=np.linalg.norm(f);n=unit(np.cross(e,f))
        v,u=np.mgrid[:h,:w].astype('f')
        u=(u+.5)/w;v=(v+.5)/h
        pos=p+u[...,None]*e+v[...,None]*f
        X,Y,Z=pos.transpose(2,0,1)
        s=u*L;t=v*H
        edge=np.minimum.reduce([s,L-s,t,H-t])
        base=colors[c]
        alpha=0
        if c in bright:
            up=(v if abs(f[2])>abs(e[2]) else u)
            if f[2]+e[2]<0:up=1-up
            if c in ('view','window'):col=skyline(X+Y+3.12*(Z>3.32),up)
            else:col=mix(np.array([255,189,132]),np.array([255,246,217]),sm(up))
            col*=.8+.2*sm(edge[...,None]*15)
            alpha=255
        else:
            z=Z-np.where(Z>3.32,3.35,.45)
            # A few broken brush accents and inset rims instead of grain noise.
            tone=1-.16*(1-sm(edge*69))+.07*sm(1-abs(edge-.022)*65)
            if c in ('art','art2','art3','wallpaper'):
                base=artwork[y:y+h,x:x+w].astype('f')
            if c in ('birch','pine') and k.endswith('/Floor') and n[2]>.98:
                row=np.floor(Y/.275)
                g=(X+row*.77)/2.09
                line=np.minimum(strip(Y/.275)*.275,strip(g)*2.09)
                tone=1+.029*np.sin(row*41.1+np.floor(g)*15.9)-.115*sm(1-line*54)
                tone+=.038*sm(1-abs(line-.026)*62)*sm(.5+np.sin(4*X+Y))
                tone+=.014*np.sin(Y*36+np.sin(X*3)*.42)
            elif c in ('cedar','walnut','teak','amber','honey','birch','pine','lightwood'):
                g,d=(s,t) if L>H else (t,s)
                tone+=.011*np.sin(d*39+.58*np.sin(g*5.2))
                tone+=.087*sm(1-abs(t-.034)*70)*sm(.6+.6*np.cos(s*4.3))
                if c=='amber' and Y.mean()>6.28 and n[1]<-.95:
                    # Muted eau-de-nil cabinet enamel with a recessed edge.
                    base=np.array([128,171,168],'f')
                    tone+=.093*sm(1-abs(edge-.042)*64)-.095*sm(1-abs(edge-.062)*82)
            elif c=='mat':
                tone+=.012*np.sin(92*t)
            elif c=='denim' and n[2]>.9:
                # Woven border motif, kept off the central standing mark.
                r=abs(strip(s/.185)+strip(t/.185)-.52)
                tone+=.15*sm((.11-r)*16)*sm((.29-edge)*28)*sm((edge-.136)*36)
            elif c in ('plaster','lime') and n[1]<-.92:
                tile=(Y>6.96)&(X<-1.43)&(Z<2.71)&(Z>1.335)
                grout=(strip(X/.24+.5*np.floor(Z/.125))<.029)|(strip(Z/.125)<.063)
                base=mix(base,np.array([198,218,219]),tile.astype('f'))
                tone+=tile*(.13*grout+.025*np.sin(np.floor(X/.24)*7+np.floor(Z/.125)*4))
            # Trace the real cutaway (both stories, including non-collider furniture).
            # Ambient penumbra, cel-shaped key and window shadows stay fixed on orbit.
            origins=(pos.reshape(-1,3)+n*.002).astype('f')
            ao=np.zeros((h,w),'f')
            sun=np.zeros_like(ao)
            for _ in range(12):
                ray=rng.standard_normal(origins.shape,dtype='f')
                ray/=np.linalg.norm(ray,axis=1)[:,None];ray+=n
                ray/=np.linalg.norm(ray,axis=1)[:,None]
                d=sc.run(origins,ray,output=1)['tfar'].reshape(h,w)
                ao+=sat(1-d/1.05)**2/12
            ao=smooth(ao,10)
            for direction,energy in zip(rays,[1.,.98,.76,.83]):
                fac=n@direction
                if fac<.05:continue
                hit=sc.run(origins,np.tile(direction,(len(origins),1)),output=1)
                sun+=glass[hit['primID']].reshape(h,w)*min(1,fac*2.3)*energy
            sun=sat(smooth(sun,1))
            center=origins.mean(0)
            lamp=lamps[np.linalg.norm(lamps-center,axis=1).argmin()]
            # Avoid the lamp shade itself. Test visibility beneath the pendant.
            tolight=lamp-origins
            dist=np.linalg.norm(tolight,axis=1)
            tolight/=np.maximum(dist,.001)[:,None]
            hit=sc.run(origins,tolight,output=1)['tfar']
            lit=smooth(((hit>dist-.085)*sat((tolight*n).sum(1)*2.4)).reshape(h,w),2)
            lit*=.89*sm((3.6-dist.reshape(h,w))*.53)+.11
            cool=np.array([.717,.737,.878])+sat(z[...,None]*.52)*[.105,.086,.048]
            side=sm((n[0]*-.53+n[1]*-.35+n[2]*.83+.08)*2.9)
            ambient=cool+side*np.array([.052,.036,.01])
            key=ambient+lit[...,None]*[.125,.093,.063]+sun[...,None]*[.31,.253,.135]
            occlusion=ao*.54+.14*sm((ao-.27)*5)
            col=base*tone[...,None]*key*(1-occlusion[...,None]*[1.06,1.,.76])
            col+=ao[...,None]*[9,6,18]+sun[...,None]*[17,14,9]
            # Air and pale reflected sky near the window reveal.
            near=sat(1-np.minimum(abs(abs(X)-4.31*factor),abs(Y-7.08*factor))*1.12)
            col+=near[...,None]*sm(z[...,None]*.8)*[2,5,9]
        rgba=np.empty((h,w,4),'u1')
        rgba[:,:,:3]=np.clip(col+.5,0,255)
        rgba[:,:,3]=alpha
        atlas[y-3:y+h+3,x-3:x+w+3]=np.pad(rgba,((3,3),(3,3),(0,0)),mode='edge')
        if j%750==0:print(j,k,flush=True)
    Image.fromarray(atlas).save(dest,compress_level=4)
    print(dest,flush=True)
if __name__=='__main__':bake()
