"""Build the clothing-only atelier pack, no character meshes or animations exported."""
import os, sys, uuid, io, math, json, struct, csv
from pathlib import Path
import numpy as np
here=Path(__file__).resolve().parent
os.chdir(here.parent/'wardrobe-fit')
sys.path.insert(0,os.getcwd())
from surface import Skin, parse, current, cat, bones, A, unit, norm, preset

out=here/'patterns'
app=out/'Appearance'
urp=out/'Urp'
for folder in (out,app,urp):folder.mkdir(exist_ok=True)
def dump(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
v,n,w,ix,tri,m,bp=parse('Selestia_body')
v=current(v,m)
body=v*1000
pi=np.pi
sin,cos=np.sin,np.cos
# Use actual horizontal cuts, not scaled copies of the body. The fitted outline
# is the support envelope of each cut. Only new textile panels are exported.
heights=np.arange(500,1125,2)
angles=np.linspace(-pi,pi,129)
directions=np.array([sin(angles[:-1]),-cos(angles[:-1])]).T
edges=np.unique(np.sort(np.vstack([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]),1),axis=0)
a,b=body[edges].transpose(1,0,2)
cuts=[];centers=[]
for h in heights:
    rows=(a[:,2]>=h)!=(b[:,2]>=h)
    p,q=a[rows],b[rows]
    section=(p+(q-p)*((h-p[:,2])/(q[:,2]-p[:,2]))[:,None])[:,:2]
    if h>1080:section=section[abs(section[:,0])<37]
    elif h>990:section=section[abs(section[:,0])<117]
    origin=np.array([0.,(section[:,1].max()+section[:,1].min())*.5])
    centers.append(origin[1])
    sup=((section-origin)@directions.T).max(0)
    radius=(sup[None,:]/np.maximum(.001,directions@directions.T)).min(1)
    cuts.append(np.r_[radius,radius[0]])
cuts=np.array(cuts)
for _ in range(2):
    cuts[1:-1]=(cuts[:-2]+cuts[1:-1]*2+cuts[2:])/4
    cuts[:,1:-1]=(cuts[:,:-2]+2*cuts[:,1:-1]+cuts[:,2:])/4

def wrap(t,h,gap=8):
    t,h,gap=np.broadcast_arrays(t,h,gap)
    i=np.clip((h-heights[0])/2,0,len(heights)-1.001)
    j=(t+pi)%(2*pi)*(128/(2*pi))
    r=i.astype(int);s=j.astype(int);di=i-r;dj=j-s
    radius=gap+(1-di)*((1-dj)*cuts[r,s]+dj*cuts[r,s+1])+di*((1-dj)*cuts[r+1,s]+dj*cuts[r+1,s+1])
    return np.stack([sin(t)*radius,np.interp(h,heights,centers)-cos(t)*radius,h],-1)

class Pattern:
    def __init__(self):
        self.p=[];self.uv=[];self.t=[[],[],[]];self.count=0
    def grid(self,points,mat=0):
        rows,cols,_=points.shape
        start=self.count
        self.p.append(points.reshape(-1,3));self.count+=rows*cols
        self.uv.append(np.stack(np.meshgrid(np.linspace(0,1,cols),np.linspace(0,1,rows)),2).reshape(-1,2))
        k=(np.arange(rows*cols).reshape(rows,cols)[:-1,:-1]+start).ravel()
        self.t[mat].append(np.vstack([np.stack([k,k+1,k+cols],1),np.stack([k+1,k+cols+1,k+cols],1)]))
    def cord(self,path,rad=1.4,mat=1):
        path=np.asarray(path)
        tangent=unit(np.gradient(path,axis=0))
        front=np.stack([path[:,0],path[:,1]-np.interp(path[:,2],heights,centers),np.zeros(len(path))],1)
        sideways=unit(np.cross(tangent,unit(front)))
        up=unit(np.cross(sideways,tangent))
        a=np.linspace(0,2*pi,9)[None,:,None]
        self.grid(path[:,None,:]+rad*(sideways[:,None,:]*cos(a)+up[:,None,:]*sin(a)),mat)
    def cloth(self,low,high,gap=8,span=(-pi,pi),wave=0,depth=0,pleat=0,mat=0,edge=1,fall=0):
        cols=int(128*(span[1]-span[0])/(2*pi))+2
        t,s=np.meshgrid(np.linspace(*span,cols),np.linspace(0,1,max(4,int((high-low)/4)+1)))
        z=high-(high-low)*s+(depth*cos(wave*t)-fall*cos(t))*s
        r=gap+pleat*s*(1+cos(wave*t))
        points=wrap(t,z,r)
        self.grid(points[::-1],mat)
        if edge is not None:
            self.cord(points[-1],1.35,edge)
            if span!=(-pi,pi):
                self.cord(points[:,0],1.05,edge);self.cord(points[:,-1],1.05,edge)
    def ribbon(self,start,end,width=5,mat=1,gap=12):
        a,z=start;b,y=end
        t=np.linspace(0,1,max(10,int(np.hypot((a-b)*110,z-y)/3)))
        offset=np.linspace(-.5,.5,4)
        theta=a+(b-a)*t[:,None]+offset[None,:]*width/110
        self.grid(wrap(theta,(z+(y-z)*t)[:,None],gap),mat)
    def ring(self,t,z,r=8,mat=2,gap=15):
        u=np.linspace(0,2*pi,33)
        self.cord(wrap(t+r*sin(u)/110,z+r*cos(u),gap),1.6,mat)
    def bow(self,t,z,size=1,mat=1,gap=17):
        u,vv=np.meshgrid(np.linspace(0,1,22),np.linspace(-1,1,10))
        for side in (-1,1):
            # Folded satin loops, two shaped tails, central metal keeper.
            x=side*(3+26*sin(pi*u)**.78)*size
            y=z+size*(vv*(4+10*sin(pi*u))+5*sin(pi*u))
            r=gap+size*(4*sin(2*pi*u)+1.4*cos(2*pi*vv))
            self.grid(wrap(t+x/108,y,r),mat)
            self.grid(wrap(t+side*size*(5+12*u+5*vv)/108,z-size*(2+u*(32-6*abs(vv))),gap-4+u*3),mat)
        self.ring(t,z,5*size,2,gap+3)
    def lacing(self,lo,hi,t=.21,k=5):
        for side in (-1,1):
            self.ribbon((side*t,lo-2),(side*t,hi+2),6,1,12)
            for h in np.linspace(lo,hi,k+1):self.ring(side*t,h,2.6,2,14)
            for h in np.linspace(lo,hi,k+1)[:-1]:
                u=np.linspace(0,1,20)
                self.cord(wrap(side*t*(1-2*u),h+u*(hi-lo)/k,15+side*.9),1.2,1)
    def cross(self,t,z):
        self.ribbon((t,z-19),(t,z+12),4,2,17)
        self.cord(wrap(np.linspace(t-.08,t+.08,10),z+3,18),1.8,2)
    def finish(self):
        x=np.vstack(self.p)/1000
        triangles=[np.vstack(arr) for arr in self.t if arr]
        assert len(triangles)==3
        faces=np.vstack(triangles)
        # Orient radial panels outward. Tubes retain their own continuous winding.
        a,b,c=x[faces].transpose(1,0,2)
        normal=np.cross(b-a,c-a)
        assert norm(normal).min()>1e-14
        normals=np.zeros_like(x)
        for j in range(3):np.add.at(normals,faces[:,j],unit(normal))
        _,identity=np.unique(np.rint(x*1e6).astype(int),axis=0,return_inverse=True)
        identity=identity.ravel()
        joined=np.zeros_like(x)
        np.add.at(joined,identity,normals)
        normals=unit(joined[identity])
        return x,np.vstack(self.uv),triangles,normals

def pattern(id):
    g=Pattern()
    panel=g.cloth;tie=g.ribbon;bow=g.bow;ring=g.ring
    if id==1:
        panel(817,873,14,fall=9);panel(1089,1108,6)
        for i in range(3):
            h=860-16*i
            g.cord(wrap(np.linspace(-.15,.15,24),h,18),1.3,2)
            for side in (-1,1):ring(side*.13,h,3,1,19)
        bow(.83,848,.9,1,21)
    elif id==2:
        panel(660,799,12,wave=22,depth=4,pleat=9,fall=-13)
        panel(787,850,13);panel(806,827,16,mat=1,edge=2)
        for j in range(5):
            z=782-j*20
            tie((.12,z),(.21,z-10),11,1,33);tie((.21,z-10),(.12,z-20),11,1,33)
        bow(0,818,1.3,0,24);bow(pi,821,1.7,0,24)
    elif id==3:
        panel(765,782,8,wave=24,depth=3,pleat=2,mat=1,edge=0)
        panel(1087,1100,6,wave=16,depth=1.5,pleat=2,mat=1,edge=0)
        for side in (-1,1):
            bow(side*1.14,773,.63,0,18);ring(side*1.14,753,4)
        bow(0,1094,.52,0,13)
    elif id==4:
        panel(660,769,17,wave=26,depth=6,pleat=10,mat=1,edge=0)
        panel(685,811,12,wave=16,depth=5,pleat=9)
        panel(698,807,32,(-.72,.72),wave=14,depth=3,pleat=4,mat=1,edge=0,fall=14)
        panel(793,829,15,mat=1,edge=0);bow(pi,815,1.5,0,23)
        for side in (-1,1):bow(side*.82,795,.88,0,23)
        ring(0,809,7,2,37)
    elif id==5:
        panel(820,894,9);panel(848,856,10,mat=1,edge=2)
        for s in (-1,1):tie((s*.67,826),(s*1.23,890),9,1,13)
        ring(0,853,6,2,14)
    elif id==6:
        for side in (-1,1):
            span=(.55,pi) if side==1 else (-pi,-.55)
            panel(675,883,12,span,wave=8,depth=7,pleat=7,fall=-18)
            bow(side*.56,866,.65,1,18)
        panel(1088,1101,5);ring(0,1091,5,2,11)
    elif id==7:
        panel(790,805,9,edge=2);panel(846,854,9,edge=2)
        for s in (-1,1):
            tie((s*.81,850),(s*.1,791),7,0);tie((s*.07,797),(s*.96,703),7,0)
            tie((s*1.48,797),(s*1.05,694),8,0)
            ring(s*1.03,702,6)
        bow(0,795,.83);ring(0,850,6)
    elif id==8:
        panel(776,895,10,fall=21);g.lacing(784,880,.28,6)
        for side in (-1,1):
            tie((side*.74,838),(side*1.24,697),8,0)
            tie((side*1.11,792),(side*.27,705),6,0)
            ring(side*1.22,703,6);ring(side*.3,709,5)
        bow(0,884,.65,1,20)
    elif id==9:
        panel(755,850,11,fall=27);panel(809,840,14,mat=1,edge=0)
        for s in (-1,1):
            tie((s*.42,835),(s*1.14,700),10,0,17)
            tie((s*1.35,810),(s*.35,687),10,0,15);ring(s*.87,748,6,2,20)
        ring(0,825,10,2,20);ring(0,825,6,2,20)
    elif id==10:
        panel(604,823,17,(-.38,.38),wave=10,depth=4,pleat=3,fall=10)
        panel(784,877,10);g.cross(0,648);g.cross(0,842)
        panel(1089,1109,6,edge=2);bow(0,1095,.47)
    elif id==11:
        panel(786,881,11,wave=8,depth=8,fall=16)
        panel(774,797,14,wave=24,depth=3,pleat=4,mat=1,edge=2)
        g.lacing(806,870,.22,4);bow(pi,800,1.3,1,19);bow(0,795,.67,1,25)
    elif id==12:
        panel(775,886,12,fall=31);g.lacing(792,872,.24,5)
        for s in (-1,1):
            tie((s*.21,756),(s*1.48,857),8,1,16)
            tie((s*.6,880),(s*1.35,729),7,1,14)
            ring(s*1.33,731,5)
        panel(1089,1105,6);bow(0,1096,.73,0,14)
    elif id==13:
        panel(805,826,10);panel(865,875,9)
        for s in (-1,1):
            tie((s*1.2,874),(s*.05,817),5,0)
            tie((s*.05,817),(s*1.14,746),5,0);ring(s*1.13,749,4)
            bow(s*.71,869,.53,1,16)
        ring(0,817,8,2,17);panel(1092,1102,6,edge=1)
    else:
        panel(1087,1110,6);panel(826,849,11,fall=7)
        for s in (-1,1):
            tie((s*1.37,875),(s*.15,826),5,1,14)
            tie((s*.15,826),(s*1.17,766),4,1,14)
        ring(0,1095,6,2,13);ring(0,826,5,2,16)
    return g.finish()
