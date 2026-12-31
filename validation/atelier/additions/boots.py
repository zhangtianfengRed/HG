"""Look 17. Separate open-work stockings and boot shafts over the stock ankle boots."""
from tailoring import *
from fitted import skin_surface,nearest

class Legwear(Cloth):
    def grid(self,points,mat=0):
        super().grid(points,mat)
        # Mirrored strips need reversed winding. The transport tube has the
        # same inward winding on both legs, independent of the centreline.
        if points.shape[1]==7 or points[0,0,0]<0:
            self.t[mat][-1]=self.t[mat][-1][:,::-1]

def knee_weights(d):
    # Transfer weights from inside the closest skin triangle along the bending crease.
    ii=np.flatnonzero((d[:,2]>.345)&(d[:,2]<.465))
    x=d[ii,:3]
    dist,delta,faces=nearest(x,skin_surface(),True)
    assert np.all(faces>=0)
    vertices=tri[faces]
    a,b,c=v[vertices].transpose(1,0,2)
    edge1=b-a;edge2=c-a;off=x-delta-a
    n=np.cross(edge1,edge2)
    def area(u,v):return np.sum(np.cross(u,v)*n,1)/np.maximum(1e-22,np.sum(n*n,1))
    s=area(off,edge2);t=area(edge1,off)
    bary=np.clip(np.stack([1-s-t,s,t],1),0,1)
    raw=np.zeros((len(ii),len(bones)))
    np.add.at(raw,(np.arange(len(ii))[:,None,None],ix[vertices]),w[vertices]*bary[:,:,None])
    idx=np.argsort(-raw,axis=1)[:,:4]
    wt=np.take_along_axis(raw,idx,axis=1)
    d[ii,8:12]=idx
    d[ii,12:16]=wt/wt.sum(1,keepdims=True)

def radius(h):
    return np.interp(h,[90,150,250,300,385,430,510,635],[25,23,38,42,39,43,53,67])

def fishnet(g):
    for side in (-1,1):
        def on(theta,h,r=2.1):
            # Local allowance at the back of the knee, clear of the boot wall.
            bend=2.6*np.exp(-((h-419)/18)**2)*np.clip((-cos(theta)-.55)/.35,0,1)
            return limb(False,side,side*theta,h,r+bend)
        # Two uninterrupted sets of bias strips. The gaps are actual openings.
        h=np.linspace(108,627,213)
        twist=np.r_[0,np.cumsum(np.diff(h)*.83/radius((h[1:]+h[:-1])*.5))]
        u=np.array([-.72,.72])
        for j in range(16):
            for sign in (-1,1):
                t=2*pi*j/16+sign*twist
                g.grid(on(t[:,None]+u/radius(h)[:,None],h[:,None]),0)
        q,r=axes(9,113)
        theta=2*pi*q
        g.grid(on(theta,105+8*r,2.7),1)
        g.grid(on(theta,625+22*r,2.9),0)
        g.grid(on(theta,646+4*r,3.4),1)
        g.grid(on(theta,619+8*r+2*cos(20*theta)*(1-r),3.2),1)
        for z in (625,644,649):
            g.cord(on(np.linspace(0,2*pi,113),z,3.6),.78,0)
        # Small antique nickel clasp on the outside of each welt.
        t=np.linspace(0,2*pi,29)
        g.cord(on(1.1+.075*sin(t),636+6*cos(t),4.2),1.15,2)

def footwear(g,no):
    if no!=17:return
    for side in (-1,1):
        def on(theta,h,r=0):
            # Ease over the ankle boot, taper at the instep and allow room for the net.
            gap=np.interp(h,[90,110,129,164,265,367,421,464,510],[5.5,6,7,6,5.7,6.6,7,6,6.5])
            return limb(False,side,side*theta,h,gap+r)
        def rim(t):return 500+8*cos(t)+3*sin(t)
        u,r=axes(117,81)
        t=2*pi*u
        g.grid(on(t,92+(rim(t)-92)*r),0)
        u,r=axes(8,101)
        t=2*pi*u
        top=rim(t)
        g.grid(on(t,top-18+19*r,1.3),1)
        g.grid(on(t,top-7+3.2*r,1.85),3)
        for z in (0,-18):
            g.cord(on(t[0],top[0]+z,1.9),1.18,1)
        # Outer seam, inset red tab, and twin rails for the laces.
        h=np.linspace(128,483,126)
        g.cord(on(1.63,h,1.05),1.15,1)
        u,r=axes(26,5)
        g.grid(on(1.52+u*.20,452+r*39,1.65),1)
        g.grid(on(1.59+u*.062,457+r*31,2.1),3)
        u,r=axes(10,73)
        g.grid(on(u*2*pi,122+12*r,1.6),1)
        g.grid(on(u*2*pi,125+2.6*r,2.1),3)
        for k in (-1,1):
            def rail(z):return 1.03+k*11/radius(z)
            h=np.linspace(131,240,52)
            g.cord(on(rail(h),h,1.2),1.65,1)
            circle=np.linspace(0,2*pi,19)
            for j in range(8):
                z=138+j*13.6
                g.cord(on(rail(z)+2.25*sin(circle)/radius(z),z+2.25*cos(circle),3),.87,2)
                if j==7:continue
                w0=np.linspace(0,1,13)
                g.cord(on(1.03+k*(1-2*w0)*11/radius(z+w0*13.6),z+w0*13.6,
                          3.15+(.9+k*.75)*sin(pi*w0)),1.26,1)
