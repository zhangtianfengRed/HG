"""Fit only the measured loose panels, preserving their seams, openings and UVs."""
from tailoring import *
from distance import nearest

@lru_cache(None)
def skin_surface():
    return Skin(v,tri)

class Fitted(Cloth):
    def __init__(self):
        super().__init__()
        self.layout=[]

    def grid(self,points,mat=0):
        self.layout.append((points.shape,mat))
        super().grid(points,mat)

    def finish(self):
        # Project ribbon centres as a unit, so a round thread stays round.
        anchors=[];allowances=[]
        for pts,(shape,role) in zip(self.p,self.layout):
            q=pts.reshape(shape)
            if shape[1]==7:q=q[:,:6].mean(1,keepdims=True)
            anchors.append(q)
            clearance=2.5 if role==3 else 3.4
            if q[:,:,2].max()<850:
                clearance=6.8 if role==2 else 5.0
            allowances.append(np.full(q.size//3,clearance))
        x=np.vstack([q.reshape(-1,3) for q in anchors])
        mask=(x[:,2]>=810)&(x[:,2]<=1078)&(abs(x[:,0])<125)
        delta=np.zeros_like(x)
        dist,vec=nearest(x[mask]/1000,skin_surface())
        dist*=1000
        target=np.concatenate(allowances)[mask]
        valid=(dist>target)&(dist<32)
        # Leave room for raised piping and avoid collapsing across concavities.
        delta[mask]=-vec*1000*np.where(valid,np.minimum(.79,1-target/np.maximum(.1,dist)),0)[:,None]
        start=0
        for pts,q,(shape,role) in zip(self.p,anchors,self.layout):
            count=q.size//3
            move=delta[start:start+count].reshape(q.shape).copy()
            start+=count
            for _ in range(2):
                move[1:-1]=(move[:-2]+2*move[1:-1]+move[2:])/4
                if move.shape[1]>4:
                    move[:,1:-1]=(move[:,:-2]+2*move[:,1:-1]+move[:,2:])/4
            limit=norm(delta[start-count:start]).reshape(q.shape[:2])
            move*=np.minimum(1,limit/np.maximum(1e-10,np.linalg.norm(move,axis=2)))[...,None]
            pts.reshape(shape)[:]+=move
        return super().finish()
