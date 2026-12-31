"""Stage only meshes, textures and clip data for the isolated fitting project."""
from sm_proportions import *
from UnityPy.helpers.MeshHelper import MeshHandler
import shutil, json,hashlib
types={'运动鞋':('Shoes',5),'长筒袜':('Socks',3),'白衬衫':('Shirt',1),
       '百褶裙':('Skirt',2),'复古夹克':('Jacket',1),'胸衣':('Bra',8),'内裤':('Panty',8)}
out=dst/'Resources/Missions'
(out/'Textures').mkdir(parents=True,exist_ok=True)
rows=[]
# A smooth, regularized displacement field driven only by corresponding rest joints.
match=['Hips','Spine','Chest','Neck','Head']
match += [b+'_'+side for b in ('UpperLeg','LowerLeg','Foot','Toe','UpperArm','LowerArm','Hand','Breast') for side in ('L','R')]
src=np.array([source[k] for k in match])*100
dest=np.array([target[k] for k in match])
def kernel(v):return np.linalg.norm(v[:,None,:]-src[None,:,:],axis=-1)
aff=np.c_[np.ones(len(src)),src]
mat=np.block([[kernel(src)-np.eye(len(src))*.004,aff],[aff.T,np.zeros((4,4))]])
solution=np.linalg.solve(mat,np.vstack((dest-src,np.zeros((4,3)))))
def warp(p):
    return p+np.c_[kernel(p),np.ones(len(p)),p]@solution
assert np.max(np.linalg.norm(warp(src)-dest,axis=1))<.002

