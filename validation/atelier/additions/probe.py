"""Static panel samples on the waist seam, shoulder, trim, and individual garments."""
from append import *
from refine import bend
from collections import Counter

def pose(sign):
    stress=abs(sign)==2
    if stress:sign//=2
    d=np.broadcast_to(np.eye(4),(78,4,4)).copy()
    def rotate(bone,indices,degrees,axis):
        pivot=np.linalg.inv(bp[bones.index(bone)])[:3,3]
        u=math.radians(degrees*sign);a=cos(u);b=sin(u)
        r=np.array([[1,0,0],[0,a,-b],[0,b,a]]) if axis==0 else np.array([[a,0,b],[0,1,0],[-b,0,a]])
        step=np.eye(4);step[:3,:3]=r;step[:3,3]=pivot-r@pivot
        d[indices]=d[indices]@step
    rotate('Spine',[1,2,3,4,*range(17,65)],7,1)
    rotate('UpperLeg_L',list(range(65,69)),17,0);rotate('UpperLeg_R',list(range(69,73)),-17,0)
    if stress:
        rotate('Breast_L',[59,60,61],11,0);rotate('Breast_R',[62,63,64],11,0)
        rotate('UpperArm_L',list(range(18,38)),-62*sign,1)
        rotate('UpperArm_R',list(range(39,59)),62*sign,1)
        rotate('LowerLeg_L',[66,67,68],32,0);rotate('LowerLeg_R',[70,71,72],18,0)
    rotate('LowerArm_L',[*range(19,37)],20,1);rotate('LowerArm_R',[*range(40,58)],-20,1)
    return d
from distance import nearest
def confirmed(points,surface):
    return nearest(points,surface)[0]

def verify(path):
    data=load(path/'catalog.json')
    rows=[];suspects=[]
    for sign in (0,1,-1,2,-2):
        trans=pose(sign)
        surface=Skin(bend(v,ix,w,trans),tri)
        for mesh in data['meshes']:
            if not mesh['id'].startswith('atelier-new') or mesh['original']:continue
            focus=mesh['id'].split('-')[1:3] in (['new14','Shirt'],['new16','Shirt'],['new17','Shoes'],['new17','Stockings'])
            if abs(sign)==2 and not focus:continue
            d,sub=pack.readpart(path,mesh)
            x=bend(d[:,:3],d[:,8:12].astype(int),d[:,12:16],trans)
            faces=np.vstack(sub)
            which=np.repeat(np.arange(len(sub)),list(map(len,sub)))
            sample=np.arange(0,len(faces),1 if sign==0 or focus else max(1,len(faces)//4500))
            a,b,c=x[faces[sample]].transpose(1,0,2)
            pts=np.vstack([(a+b+c)/3,(a+b)/2,(a+c)/2,(b+c)/2])
            dist=surface.hit(pts)[0]
            idx=np.flatnonzero((dist<-.0006)&(dist>-.025))
            if len(idx):dist[idx]=confirmed(pts[idx],surface)
            bad=np.flatnonzero((dist<-.0006)&(dist>-.025))
            for j in bad:
                face=sample[j%len(sample)]
                suspects.append([mesh['id'],sign,face,which[face],round(dist[j]*1000,3),*np.round(d[faces[face],:3].mean(0)*1000,1)])
            rows.append([mesh['id'],sign,len(pts),len(bad),round(dist[bad].min()*1000,2) if len(bad) else 0])
        print(sign,[(r[0][11:-6],r[3],r[4]) for r in rows if r[1]==sign and r[3]],flush=True)
    export('samples.csv',[['part','step','samples','suspect','worst_mm']]+rows)
    export('contacts.csv',[['part','step','face','slot','mm','x','y','z']]+suspects)
    print('Sample count',sum(r[2] for r in rows),'suspects',len(suspects))
if __name__=='__main__':verify(stage)
