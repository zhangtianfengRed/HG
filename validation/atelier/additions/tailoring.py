"""Clothing-only pattern surfaces in millimetres. No body faces exported."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from model import *
from build import skin
from functools import lru_cache

def form(angle,z,gap=4):
    t,h,r=np.broadcast_arrays(angle,z,gap)
    point=wrap(t,h,r)
    # Smooth the short transition from the band to the upper curved panels.
    y=np.clip((h-899)/29,0,1)
    tangent=wrap(t,899,r)*(1-y[...,None])+wrap(t,928,r)*y[...,None]
    blend=np.clip((1.7-abs((t+pi)%(2*pi)-pi))/.6,0,1)*((h>899)&(h<928))
    shift=(tangent-point)*blend[...,None]
    shift[...,1]=np.minimum(shift[...,1],0)
    return point+shift

def axes(m=25,n=36):
    return np.meshgrid(np.linspace(0,1,n),np.linspace(0,1,m))

@lru_cache(None)
def limb_table(arm,side):
    axis=0 if arm else 2
    axis1,axis2=(1,2) if arm else (0,1)
    aa=a.copy();bb=b.copy()
    if arm:aa[:,0]*=side;bb[:,0]*=side
    samples=np.arange(150,487,3) if arm else np.arange(84,660,2)
    tables=[]
    for h in samples:
        rows=(aa[:,axis]>=h)!=(bb[:,axis]>=h)
        p,q=aa[rows],bb[rows]
        cross=(p+(q-p)*((h-p[:,axis])/(q[:,axis]-p[:,axis]))[:,None])[:,[axis1,axis2]]
        if not arm:cross=cross[cross[:,0]*side>0]
        mid=(cross.min(0)+cross.max(0))/2
        support=((cross-mid)@directions.T).max(0)
        radius=(support[None,:]/np.maximum(.001,directions@directions.T)).min(1)
        trace=mid+directions*radius[:,None]
        tables.append(np.vstack((trace,trace[0])))
    return samples,np.array(tables)

def limb(arm,side,t,h,gap=4):
    t,h,gap=np.broadcast_arrays(t,h,gap)
    samples,table=limb_table(arm,side)
    row=np.interp(h,samples,np.arange(len(samples))).clip(0,len(samples)-1.001)
    col=(t+pi)%(2*pi)*128/(2*pi)
    i=row.astype(int);j=col.astype(int)
    dy=(row-i)[...,None];dx=(col-j)[...,None]
    pair=(table[i,j]*(1-dx)+table[i,j+1]*dx)*(1-dy)+(table[i+1,j]*(1-dx)+table[i+1,j+1]*dx)*dy
    x=pair[...,0]+gap*sin(t);y=pair[...,1]-gap*cos(t)
    return np.stack([side*h,x,y] if arm else [x,y,h],-1)

class Cloth(Pattern):
    def __init__(self):
        super().__init__()
        self.t.append([]) # translucent tulle
    def cord(self,path,rad=1.25,mat=1):
        # Parallel transport keeps piping round at changes of direction.
        path=np.asarray(path)
        tangent=unit(np.gradient(path,axis=0))
        ref=np.array([0.,-1.,0.])
        if abs(tangent[0,1])>.93:ref=np.array([0.,0.,1.])
        old=np.vstack((tangent[:1],tangent[:-1]))
        rot=np.cross(old,tangent)
        def lead(u):
            k=np.zeros((len(u),3,3))
            k[:,0,1]=-u[:,2];k[:,0,2]=u[:,1];k[:,1,2]=-u[:,0]
            return k-k.transpose(0,2,1)
        k=lead(rot)
        transport=np.eye(3)+k+(k@k)/np.maximum(.001,1+np.sum(old*tangent,1))[:,None,None]
        ref-=tangent[0]*np.dot(ref,tangent[0])
        vectors=[]
        for step in transport:
            ref=step@ref;vectors.append(ref)
        v1=unit(np.array(vectors));v2=unit(np.cross(v1,tangent))
        angle=np.linspace(0,2*pi,7)[None,:,None]
        self.grid(path[:,None,:]+rad*(cos(angle)*v1[:,None,:]+sin(angle)*v2[:,None,:]),mat)

    def tape(self,points,width=4,mat=0,gap=5.5):
        track=np.array(points,float)
        length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(track,axis=0)*[88,1],axis=1))]
        u=np.linspace(0,length[-1],max(8,int(length[-1]/2.2)))
        angle,z=[np.interp(u,length,s) for s in track.T]
        a1=angle[:,None];h=z[:,None]
        step=np.gradient(angle)*85;rise=np.gradient(z)
        scale=np.linspace(-.5,.5,4)[None,:]*width/np.maximum(.001,np.hypot(step,rise))[:,None]
        grid=form(a1+scale*rise[:,None]/85,h-scale*step[:,None],gap)
        self.grid(grid,mat)
    def field(self,lo,hi,half=pi,mat=0,gap=4,trim=True):
        u,vv=axes(max(8,int((hi-lo)/3)+1),max(12,int(half*38)+1))
        t=(u*2-1)*half;z=lo+(hi-lo)*vv
        p=form(t,z,gap);self.grid(p,mat)
        if trim:
            self.cord(p[0],1.25,1);self.cord(p[-1],1.25,1)
    def cup(self,side,kind,mat=0):
        u,vv=axes(25,40)
        t=.08+u*1.27
        lo=927+17*u**3+5*(1-u)**6
        hi=964+22*sin(pi*u)**.86-9*u
        if kind==3:hi=959+30*sin(pi*u)**1.6-7*u
        if kind==6:hi=968+26*sin(pi*u)**1.1-14*u
        if kind==11:hi=965+21*sin(pi*u)**1.2-11*u
        if kind==12:hi=960+32*sin(pi*u)**1.1-5*u
        if kind==15:hi=948+40*sin(pi*u*.82)**1.12
        if kind==7:hi=lo+10+4*sin(u*pi);lo-=2
        if kind==13:
            t=.24+u*.70
            lo=924+3*sin(pi*u)
            hi=979+14*sin(pi*u)
        h=lo+(hi-lo)*vv
        p=form(t*side,h,4.3+1.7*sin(pi*u)*sin(pi*vv))
        self.grid(p if side>0 else p[:,::-1],mat)
        self.cord(p[0],1.55,1);self.cord(p[-1],1.35,1)
        if kind in (3,6,11,12,15):
            # Scallop strip follows the shaped neckline.
            q,r=axes(5,100)
            edge=np.interp(q,u[0],hi[0])
            self.grid(form(side*(.08+q*1.27),edge+(4+2.6*cos(q*18*pi))*r,6+r*1.7),1)
            if kind in (12,15):
                for k in range(9):
                    a=np.linspace(0,2*pi,20);center=(k+.5)/9
                    self.cord(form(side*(.08+center*1.27+.053*sin(a)),np.interp(center,u[0],hi[0])-4+4*cos(a),7.5),.72,1)
    def badge(self,side,heart=False):
        t=np.linspace(-pi,pi,65)
        if heart:x=sin(t)**3;y=(13*cos(t)-5*cos(2*t)-2*cos(3*t)-cos(4*t))/16
        else:
            x=np.interp(t,[-pi,-pi/3,pi/3,pi],[0,-1,1,0])
            y=np.interp(t,[-pi,-pi/3,pi/3,pi],[1,-.62,-.62,1])
        r=np.linspace(.015,1,10)[:,None]
        p=form(side*(.53+r*x*(.212 if heart else .16)),954+r*y*(17 if heart else 15),(2.4 if heart else 8)+1.4*(1-r))
        self.grid(p,1);self.cord(p[-1],.78,1)
    def collar(self,h=13):
        self.field(1090,1090+h,mat=0,gap=4)
        self.ring(0,1091,5,2,8)
    def panty(self,height,half,back,mat=0,frill=False,low=682):
        for direction,span in [(0,half),(pi,back)]:
            u,vv=axes(29,37)
            t=direction+(u*2-1)*(.107+(span-.107)*vv**1.45)
            z=low+(height-low)*vv+vv*(u*2-1)**2*9
            p=form(t,z,4.5)
            self.grid(p,mat)
            for edge in (p[:,0],p[:,-1],p[-1]):self.cord(edge,1.5,1)
        # Curved fabric bridge; leave both leg openings free.
        u,vv=axes(42,37)
        first=form((u[0]*2-1)*.107,low,4.5)
        last=form(pi-(u[0]*2-1)*.107,low,4.5)
        p=(1-vv[...,None])*first+vv[...,None]*last
        p[:,:,0]*=1-.58*sin(vv*pi)
        p[:,:,2]-=18*sin(pi*vv)**.65+4*sin(pi*vv)
        self.grid(p,mat)
        for side in (-1,1):
            self.tape([(side*half,height+8),(side*1.6,height+29),(side*(pi-back),height+8)],7,0,5)
            if frill:
                q,vv=axes(6,88)
                h=height+8+21*(1-abs(2*q-1))
                self.grid(form(side*(half+(pi-back-half)*q),h+vv*(10+3*cos(22*pi*q)),6+vv*(2+2*cos(22*pi*q))),1)
                self.bow(side*1.22,height+25,.63,1,12)
    def sleeves(self,web=False,mat=0,snug=False):
        for side in (-1,1):
            u,vv=axes(79,39)
            t=u*2*pi;h=187+vv*279
            self.grid(limb(True,side,t,h,2.1 if snug else 4.4),3 if web else mat)
            for k in (190,460):
                self.cord(limb(True,side,np.linspace(0,2*pi,65),k,3.1 if snug else 6),1.7 if snug else 2.2,1)
            if web:
                for k in range(8):
                    line=np.linspace(190,462,73)
                    self.cord(limb(True,side,k*pi/4+.18*sin((line-190)/265*pi),line,3.1),.86,0)
                for k in range(7):
                    line=np.linspace(-pi,pi,89)
                    self.cord(limb(True,side,line,212+k*36+4*cos(line*8),3.1),.84,0)
    def thigh(self,h,depth,lace=False,criss=False):
        for side in (-1,1):
            u,vv=axes(10,105)
            theta=2*pi*u
            z=h+vv*depth
            if lace:z+=4*cos(theta*14)*vv
            point=limb(False,side,theta,z,5.6)
            self.grid(point,0 if not lace else 3)
            self.cord(point[0],1.4,1);self.cord(point[-1],1.6,1)
            if lace:
                for j in range(14):
                    c=np.linspace(0,2*pi,30)
                    for turn in (-1,1):
                        self.cord(limb(False,side,j*pi/7+.158*sin(c),h+depth*.48+7*cos(c+turn*.72),7.1),1,0)
            if criss:
                for j in range(4):
                    for k in (-1,1):
                        s=np.linspace(0,1,21)
                        self.cord(limb(False,side,side*.68+k*(s-.5)*.53,h+depth+s*18+18*j,7),1.85,0)
    def finish(self):
        x=np.vstack(self.p)/1000
        triangles=[];roles=[]
        for role,batch in enumerate(self.t):
            if not batch:continue
            f=np.vstack(batch);aa,bb,cc=x[f].transpose(1,0,2)
            f=f[norm(np.cross(bb-aa,cc-aa))>1e-13]
            assert len(f)>0
            triangles.append(f);roles.append(role)
        faces=np.vstack(triangles)
        aa,bb,cc=x[faces].transpose(1,0,2)
        normal=unit(np.cross(bb-aa,cc-aa))
        sums=np.zeros_like(x)
        for j in range(3):np.add.at(sums,faces[:,j],normal)
        _,ids=np.unique(np.rint(x*1e6).astype(int),axis=0,return_inverse=True)
        ids=ids.ravel();joined=np.zeros_like(x)
        np.add.at(joined,ids,sums)
        nn=unit(joined[ids])
        ref=x.copy();ref[:,2]=0;ref[:,1]-=np.interp(x[:,2]*1000,heights,centers)/1000
        nn[norm(nn)<.1]=unit(ref[norm(nn)<.1])
        joints,weights,deltas=skin(x)
        # The old waist-only generator excluded arms from weight transfer.
        for side in (-1,1):
            for h in range(165,490,25):
                idx=np.flatnonzero((x[:,0]*1000*side>=h)&(x[:,0]*1000*side<h+25)&(x[:,2]>.93))
                if not len(idx):continue
                pool=np.flatnonzero(abs(v[:,0]*1000*side-h-12.5)<54)
                ds=sum((x[idx,j,None]-v[pool,j][None,:])**2 for j in range(3))
                k=np.argpartition(ds,7,axis=1)[:,:8]
                near=pool[k]
                influence=(np.take_along_axis(ds,k,axis=1)+.00004)**-1.5
                raw=np.zeros((len(idx),78))
                np.add.at(raw,(np.arange(len(idx))[:,None,None],ix[near]),w[near]*influence[:,:,None])
                joints[idx]=np.argsort(-raw,axis=1)[:,:4]
                wt=np.take_along_axis(raw,joints[idx],axis=1)
                weights[idx]=wt/wt.sum(1,keepdims=True)
                for delta in deltas:delta[idx]=0
        return (np.hstack([x,np.vstack(self.uv),nn,joints,weights,*deltas]),triangles),roles
