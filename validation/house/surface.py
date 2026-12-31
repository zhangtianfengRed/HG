"""Build surface colour, stylised window reflections and metre-scale contact shading.
UV islands are packed per face. Thin and botanical parts share colour samples.
"""
from house import *
import sys
SIZE=4096
def layout():
    coords={}
    islands=[]
    for k,faces in data.items():
        for i,(c,v) in enumerate(faces):
            if k=='Garden/Planting' or len(v)!=4 or (k,i) in interiors.softNormals:continue
            p,a,_,b=np.array(v)
            w,h=np.linalg.norm(a-p),np.linalg.norm(b-p)
            if min(w,h)<.043 or max(w,h)<.20: continue
            rate=152 if c in ('view','art','art2','art3') else 122 if c=='window' else 36 if max(w,h)>5.6 else 62 if min(w,h)>.33 else 53
            islands.append((int(h*rate+1)+6,int(w*rate+1)+6,k,i))
    x,y=0,64
    height=0
    for h,w,k,i in sorted(islands,reverse=True):
        if x+w>SIZE:
            x=0;y+=height;height=0
        height=max(height,h)
        coords[k,i]=(x+3,y+3,w-6,h-6)
        x+=w
    assert y+height<=SIZE,y+height
    return coords
coords=layout()
swatches={name:np.array([8+i%128*16,8+i//128*16]) for i,name in enumerate(rgb)}
def uv_for(k,i,c,v):
    if (k,i) not in coords:return [swatches[c]/SIZE]*len(v)
    x,y,w,h=coords[k,i]
    return np.array([(x+.5,y+.5),(x+w-.5,y+.5),(x+w-.5,y+h-.5),(x+.5,y+h-.5)])/SIZE
if __name__=='__main__':
    from embreex import rtcore_scene as rc
    from embreex.mesh_construction import TriangleMesh
    rng=np.random.default_rng(174)
    sc=rc.EmbreeScene()
    triangles=[]
    for name,faces in data.items():
        for c,v in faces:
            triangles.append(v[:3])
            if len(v)==4:triangles.append([v[0],v[2],v[3]])
    for V,I in furniture.values():triangles.extend(V[:,:3][I])
    tm=TriangleMesh(sc,np.array(triangles,'f').reshape(-1,3),np.arange(len(triangles)*3,dtype='i').reshape(-1,3))
    atlas=np.zeros((SIZE,SIZE,3),dtype=np.uint8)
    emission=np.zeros_like(atlas)
    for c,(x,y) in swatches.items():atlas[y-8:y+8,x-8:x+8]=list(rgb[c])
    for c in ('shade','lamp','glowing','lit'):
        x,y=swatches[c];emission[y-8:y+8,x-8:x+8]=list(rgb[c])
    print(len(coords),'islands, pixels',sum(w*h for x,y,w,h in coords.values()),flush=True)
    def mix(a,b,t):return a+(b-a)*t[...,None]
    def clamp(t):return np.clip(t,0,1)
    def smooth(t):
        t=clamp(t)
        return t*t*(3-2*t)
    random_grid=rng.random((512,512),dtype='f')
    def noise(a,b):
        i,j=np.floor(a).astype(int),np.floor(b).astype(int)
        u,v=smooth(a-i),smooth(b-j)
        return ((1-u)*random_grid[i%512,j%512]+u*random_grid[(i+1)%512,j%512])*(1-v)+((1-u)*random_grid[i%512,(j+1)%512]+u*random_grid[(i+1)%512,(j+1)%512])*v
    def glass(X,Y,Z,u,v):
        h=Z-np.where(Z>3.32,3.35,.45)
        f=X+Y
        # Reflected sky, cloud breaks, silhouettes of neighbouring rooflines and wires.
        above=smooth((h-.86)*.96)
        col=mix(np.array([73,91,127]),np.array([103,151,198]),above)
        col+=np.exp(-((h-1.5)*2.4)**2)[...,None]*[41,37,25]
        sky=noise(f*1.65,h*4.4)*.58+noise(f*3,h*9)*.28+noise(f*9,h*17)*.14
        col+=smooth((sky-.57)*11)[...,None]*above[...,None]*[48,43,41]
        level=.81+.23*np.sin(3*f)+.29*abs(((f+.4)%1.25)-.62)
        silhouettes=smooth((level+.17*noise(f*8,h*4)-h)*75)
        col=mix(col,np.array([50,64,94])+16*noise(f*8,h*5)[...,None],silhouettes*.8)
        wires=(abs(h-(1.59+.044*(f%4-2)**2))<.005)|(abs(h-(1.64+.044*(f%4-2)**2))<.005)
        col-=wires[...,None]*[18,15,12]
        # Pale gathered drapes towards outer edges, a warm reflected room behind.
        fold=.45+.55*np.sin((u-.5)*48+np.sin(v*3)*1.4)
        a=smooth((abs(u-.5)-.258-.115*v)*20)*(.24+.17*fold)
        col=mix(col,np.array([249,226,218]),a)
        col+=np.exp(-((f+.91*h)%3.2-.51)**2*26)[...,None]*[14,15,12]
        return col
    wood={'cedar','walnut','birch','honey','pine','teak','amber','bark','smoke','bronze','end'}
    for (k,i),(x,y,w,h) in coords.items():
        c,vs=data[k][i]
        p,a,_,b=np.asarray(vs,dtype='f')
        e=a-p;f=b-p;L=np.linalg.norm(e);H=np.linalg.norm(f)
        n=unit(np.cross(e,f))
        v,u=np.mgrid[0:h,0:w].astype('f')
        u=(u+.5)/w;v=(v+.5)/h
        pos=p+u[...,None]*e+v[...,None]*f
        X,Y,Z=pos.transpose(2,0,1)
        s=u*L;t=v*H
        grain=rng.standard_normal((h,w),dtype='f')
        edge=np.minimum.reduce([s,L-s,t,H-t])
        tone=np.ones((h,w),'f')
        col=np.array(list(rgb[c]),'f')
        if c in ('view','paper','art','art2','art3','wallpaper'):
            # Skyline through translucent sheers and original framed landscapes.
            aa,bb=(u,v) if abs(f[2])>abs(e[2]) else (v,u)
            if e[2]+f[2]<0:bb=1-bb
            if c=='paper':
                col=mix(np.array([255,207,157]),np.array([255,250,225]),bb)
                tone+=.026*grain
            else:
                photo=c=='view'
                px=(X+Y)*.29 if photo else aa
                warm=c=='art2'
                ss=np.array([254,170,117] if warm else [125,188,242] if photo else [85,145,190])
                col=mix(np.array([255,245,218]),ss,bb**1.6)
                cloud=noise(6*px,bb*13)*.62+.38*noise(15*px,bb*34)
                col=mix(col,np.array([255,251,235]),.79*smooth((cloud-.524)*9)*smooth((bb-.33)*4))
                if not photo:
                    col=mix(col,np.array([255,247,183]),smooth((.143**2-(aa-.56)**2-((bb-.695)*H/L)**2)*320))
                for j in range(4):
                    hill=.318-.092*j+.23*noise(px*4.2+j,0*px+j)+.089*noise(px*13,0*px+j*.72)+.038*noise(px*57,j+px*0)
                    color=np.array([155,159,202] if warm else [118,182,161] if c=='art3' else [121,161,199])-j*np.array([28,28,24])
                    col=mix(col,color,smooth((hill-bb)*95))
                if photo:
                    col=mix(col,np.array([244,246,240]),.43+.09*np.sin(px*63+bb)+.03*np.sin(px*151))
            tone*=.78+.22*smooth(edge*14)
        elif c=='window':
            col=glass(X,Y,Z,u,v)
            tone*=.81+.19*smooth(edge*11)
        elif c in wood:
            g,d=(s,t) if L>H else (t,s)
            if 'Floor' in k:g,d=X,Y
            r=d+.014*noise(g*1.4,d*9)+.006*np.sin(g*3+d*10)
            tone+=.124*(noise(g*1.54,r*22)-.5)+.17*(noise(g*2.7,r*102)-.5)+.035*np.sin(r*330)+.021*grain
            if c in ('pine','birch') and min(L,H)>.93:
                line=np.minimum((Y%.172),.172-Y%.172)
                tone-=.17*(1-smooth(line*92))
                tone-=.12*((X+np.floor(Y/.172)*.533)%2.2<.016)
                tone+=.064*np.sin(np.floor(Y/.172)*33)
        elif c in ('lime','plaster','ivory','cream','concrete','tile','ash','pebble','path','stone'):
            tone+=.074*(noise(s*2.3,t*2.3)-.5)+.018*grain
            tone-=.12*np.exp(-np.maximum(Z,0)*3.8)
            if c in ('concrete','tile','pebble','stone'):tone+=.034*grain
        elif c=='grass':
            tone+=.29*(noise(X,Y)-.5)+.17*(noise(X*9,Y*9)-.5)+.058*grain
        elif c=='mat':
            tone+=.06*np.sin(t*197)+.02*grain
        elif c in ('slate','iron','lead','ink'):
            tone+=.07*(noise(s*3,t*3)-.5)+.012*grain
            if c=='slate' and 'Roof' in k:
                tone+=.08*(Z-7)+.045*np.cos((X if L>H else Y)*18.06)
        else:tone+=.014*grain
        if c not in ('plaster','lime','ivory','cream','pine','concrete','grass'):
            tone-=.155*(1-smooth(edge*88))
            tone+=.048*np.exp(-((edge-.022)*96)**2)
        # Cosine-sampled short-range AO. No fixed sun or hard shadow in the model.
        ao=np.zeros((h,w),'f')
        if not (Z.max()<0 or (n[2]<-.99 and np.ptp(Z)==0 and Z.max()<.4)):
            origins=(pos.reshape(-1,3)+n*.0011).astype('f')
            for j in range(10):
                ray=rng.standard_normal(origins.shape,dtype='f')
                ray/=np.linalg.norm(ray,axis=1)[:,None]
                ray+=n
                ray/=np.linalg.norm(ray,axis=1)[:,None]
                hit=sc.run(origins,ray,output=1)['tfar'].reshape(h,w)
                ao+=clamp(1-hit/1.1)**2*.1
            for j in range(14):
                m=np.pad(ao,1,mode='edge')
                ao=.33*ao+.1675*(m[:-2,1:-1]+m[2:,1:-1]+m[1:-1,:-2]+m[1:-1,2:])
        pixel=col*tone[...,None]*(1-ao[...,None]*[.526,.50,.375])
        lum=np.zeros_like(pixel)
        if c in ('view','paper','glowing','lamp','shade','lit'):
            lum=pixel*.97
        elif c!='window' and k.split('/')[0] in ('Ground','Upper','Roof') and abs(X.mean())<4.42 and Y.mean()<7.17 and (Y.mean()>.03 or X.mean()>1.16 and Y.mean()>-1.16):
            # Warm pools beneath fixtures and cool daylight near the openings.
            upper=Z.mean()>3.32
            height=Z-(3.35 if upper else .45)
            lights=[(-1.6,3.22,.91),(-2.71,1.31,2.1),(2.68,1,2.1),(-2.48,5.13,2.1)] if upper else [(-2.9,1.87,1.99),(-2.53,4.56,1.95),(2.77,1.28,1.97),(1.59,-.63,.418),(4.14,-.63,.418)]
            pool=sum(1/(1+2.6*((X-lx)**2+(Y-ly)**2+(height-lz)**2)) for lx,ly,lz in lights)
            daylight=np.exp(-.69*np.minimum(abs(4.32-abs(X)),abs(Y+np.where(X>1.12,1.05,0.))))
            lum=pixel*(.22+pool[...,None]*[.67,.44,.25]+daylight[...,None]*[.09,.16,.24])
            if n[2]>.9 and c in ('pine','birch','mat','denim','rug','sage','walnut'):
                u0=(X-.53*Y)
                direct=smooth((1.51-abs(u0+2.65))*16)*smooth((3.37-Y)*5)*(Y>0)
                direct*=smooth((abs((u0+.15)%.69-.345)-.024)*16)
                lum+=pixel*direct[...,None]*[.47,.39,.255]
        emission[y-3:y+h+3,x-3:x+w+3]=np.pad(lum.clip(0,255).astype('u1'),((3,3),(3,3),(0,0)),mode='edge')
        atlas[y-3:y+h+3,x-3:x+w+3]=np.pad(pixel.clip(0,255).astype('u1'),((3,3),(3,3),(0,0)),mode='edge')
    Image.fromarray(atlas).save(D/'KaedeAtlas.png',compress_level=3)
    Image.fromarray(emission).save(D/'InteriorLight.png',compress_level=3)
    print('Surface atlas built',flush=True)
