"""Check stocking samples under the two boot shafts. Exclude the open cuff itself."""
from probe import *
def layers():
    catalog=load(stage/'catalog.json')
    def garment(slot):
        mesh=next(i for i in catalog['meshes'] if i['id']=='atelier-new17-'+slot+'-panel')
        return pack.readpart(stage,mesh)
    net,threads=garment('Stockings')
    boots,sub=garment('Shoes')
    faces=sub[0].copy()
    a,b,c=boots[faces,:3].transpose(1,0,2)
    outward=a.copy()
    outward[:,0]-=.064*np.sign(a[:,0])
    outward[:,2]=0
    assert (np.sum(np.cross(b-a,c-a)*outward,1)>0).mean()>.99
    grid=np.vstack(threads)
    grid=grid[net[grid,2].max(1)<.488]
    rows=[]
    for step in [0,1,-1,2,-2]:
        mat=pose(step)
        def move(data):return bend(data[:,:3],data[:,8:12].astype(int),data[:,12:16],mat)
        x=move(net)
        shaft=Skin(move(boots),faces)
        a,b,c=x[grid].transpose(1,0,2)
        pts=np.vstack([x[np.unique(grid)],(a+b+c)/3,(a+b)/2,(b+c)/2,(a+c)/2])
        d=shaft.hit(pts)[0]
        risk=d>-.001
        if risk.any():d[risk]=confirmed(pts[risk],shaft)
        rows.append([step,len(pts),round(-1000*d.max(),3),sum(d>0)])
        print(*rows[-1],flush=True)
    export('layers.csv',[['pose','samples','min_clearance_mm','outside_shaft']]+rows)
    assert not any(row[-1] for row in rows)
if __name__=='__main__':layers()
