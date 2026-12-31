"""Offline horizontal expansion. Reuse the exact face order and UVs of KaedeHouse."""
import numpy as np,re
from house import arrangements,fixtures
factor=1.4
anchors=dict(entry=(-1.22,.85),coffee=(-2.954,1.94),tv=(-4.35,1.92),plant=(-3.98,.41),
    sofa=(-1.4,1.657),dining=(-2.53,4.56),kitchen=(-3.35,7.04),fridge=(-.93,7.04),
    tea=(2.77,1.31),flowers=(4.1,-.76),tub=(4.33,3.61),upperTub=(4.33,7.02),
    basin=(4.33,6.98),upperBasin=(4.33,4.04),laundry=(2.66,6.98),
    toilet=(1.25,3.61),upperToilet=(1.25,4.04),
    main=(-2.956,3.585),kids=(-4.2,5.78),study=(4.23,2.46),
    writing=(2.53,-1.02),homework=(-2.13,7.02),shelf=(1.24,3.84))
contacts={'餐椅':'dining','客厅沙发':'sofa','书桌椅':'writing','次卧凳':'homework','主卧床':'main','次卧床':'kids','书房床':'study'}
def shift(key):return np.array(anchors[key])*(factor-1)
def contact(label,x,z):return np.array((x,z))+shift(contacts[label])
def relocate(k,points):
    direct={'Sofa':'sofa','CoffeeTable':'coffee','Pendant':'coffee','Dining':'dining','Laundry':'laundry','Laptop':'homework','BedCushions':'main'}
    part=k.split('/')[-1]
    if part in direct:points[:,:2]+=shift(direct[part]);return
    x,y=points[:,:2].copy().T
    if part=='Kitchen':areas=[(x>-1.61,'fridge'),(x<=-1.61,'kitchen')]
    elif part=='Sanitary':
        areas=[(x<2.5,'toilet' if k.startswith('Ground') else 'upperToilet'),(x>=2.5,'basin' if k.startswith('Ground') else 'upperBasin')]
    elif part=='Books':areas=[(y<1,'writing'),(y>5,'homework'),((y>=1)&(y<=5),'shelf')]
    elif part=='Throws':areas=[(x>0,'study'),((x<=0)&(y<4),'main'),(y>=4,'kids')]
    else:raise ValueError(k)
    for selection,key in areas:points[selection,:2]+=shift(key)
def mount(k,faces):
    # Apply after both room scaling and rigid furniture placement. The lighting
    # bake and the serialized mesh must see exactly the same contact surfaces.
    for item in fixtures[k]:
        axis='xyz'.index(item.edge[0])
        parts=[v for c,v in faces[item.span]]
        points=np.vstack(parts)
        target=item.plane*(factor if axis<2 else 1)
        if item.bracket:
            # Turn the outer hanger into a horizontal return from wall to rail.
            # Its old centre line is at the rail. Keep the cylindrical profile.
            mid=(points.max(0)+points.min(0))/2
            length=mid[axis]-target
            sign=np.sign(length)
            for p in parts:
                depth=p[:,axis]-mid[axis]
                p[:,axis]=target+length*(p[:,2]-points[:,2].min())/np.ptp(points[:,2])
                p[:,2]=item.height-sign*depth
            continue
        delta=np.array(item.offset,float)
        contact=points[:,axis].max() if item.edge[1]=='+' else points[:,axis].min()
        delta[axis]=target-contact
        if item.center is not None:
            side=points[:,1-axis]
            delta[1-axis]=factor*item.center-(side.min()+side.max())/2
        if item.height is not None:
            delta[2]=item.height-(points[:,2].min()+points[:,2].max())/2
        for p in parts:p+=delta

def fit_curtains(k,faces):
    from interiors import curtains,tassels
    for tie,span in tassels.get(k,[]):
        # The first and last corners form the outer edge even on mirrored folds.
        edge=faces[tie][1][[0,3]].mean(0)
        parts=[v for c,v in faces[span]]
        points=np.vstack(parts)
        top=points[points[:,2]==points[:,2].max()].mean(0)
        for p in parts:p+=edge-top
    for span,right,floor in curtains.get(k,[]):
        if right is None and floor is None:continue
        parts=[v for c,v in faces[span]]
        points=np.vstack(parts)
        lo,hi=points.min(0),points.max(0)
        pivot=np.array([lo[0],0,hi[2]])
        scale=np.ones(3)
        if right is not None:scale[0]=min(1,(right*factor-.04-lo[0])/(hi[0]-lo[0]))
        if floor is not None:scale[2]=min(1,(hi[2]-floor-.025)/(hi[2]-lo[2]))
        for p in parts:p[:]=pivot+(p-pivot)*scale
        yield span,scale

def expand(data,furniture,curtain_scales=None):
    scaled={}
    for k,faces in data.items():
        if k.startswith('Garden/'):continue
        marks=dict(arrangements[k]);key=None;flags=[]
        for i,(color,verts) in enumerate(faces):
            if i in marks:key=marks[i]
            p=np.array(verts,float)
            if key:p[:,:2]+=shift(key)
            else:p[:,:2]*=factor
            faces[i]=color,p
            flags.extend([not key]*len(p))
        mount(k,faces)
        scales=list(fit_curtains(k,faces))
        if curtain_scales is not None:curtain_scales[k]=scales
        scaled[k]=np.array(flags)
    for k,(v,idx) in furniture.items():
        old=v[:,:3].copy()
        relocate(k,v)
        delta=v[:,:3]-old
        assert np.ptp(delta[idx],axis=1).max()<.00001,k
    return scaled
class Layout:
    def __init__(self):
        from house import data,furniture
        self.faces={k:list(f) for k,f in data.items()}
        self.furniture={k:(v.copy(),i) for k,(v,i) in furniture.items()}
        self.curtain_scales={}
        self.scaled=expand(self.faces,self.furniture,self.curtain_scales)
    def mesh(self,k,src,pos,dst):
        from assets import save,ref
        raw=src.read_text()
        old=raw.split('_typelessdata: ',1)[1].splitlines()[0]
        v=np.frombuffer(bytes.fromhex(old),'<f4').reshape(-1,8).copy()
        if k in self.furniture:p=self.furniture[k][0][:,:3]
        else:
            p=np.vstack([a for c,a in self.faces[k]])
            mask=self.scaled[k]
            normals=v[mask,3:6]
            normals[:,[0,2]]/=factor
            v[mask,3:6]=normals/np.maximum(1e-10,np.linalg.norm(normals,axis=1,keepdims=True))
            # Brackets are the only reoriented faces. Preserve the original
            # smoothed normals on the adjoining curtain folds.
            starts=np.cumsum([0]+[len(q) for _,q in self.faces[k]])
            for span,scale in self.curtain_scales[k]:
                n=v[starts[span.start]:starts[span.stop],3:6]
                n/=scale[[0,2,1]]
                n/=np.linalg.norm(n,axis=1,keepdims=True)
            for item in fixtures[k]:
                if not item.bracket:continue
                span=item.span
                for i in range(span.start,span.stop):
                    a,b=starts[i:i+2]
                    normal=np.cross(p[a+1]-p[a],p[a+2]-p[a])
                    v[a:b,3:6]=normal[[0,2,1]]/np.linalg.norm(normal)
        v[:,:3]=p[:,[0,2,1]]-np.array(pos)
        a,b=v[:,:3].min(0),v[:,:3].max(0)
        for name,q in [('m_Center',(a+b)/2),('m_Extent',(b-a)/2)]:
            raw=re.sub(name+r': .*',name+': {x: %.9g, y: %.9g, z: %.9g}'%tuple(q),raw)
        save(dst,raw.replace(old,v.tobytes().hex()),4300000)
        return ref(dst,4300000)
