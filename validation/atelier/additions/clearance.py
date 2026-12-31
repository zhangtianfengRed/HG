"""Compare actual front gaps and stress-test contact at the armhole on both releases."""
from probe import *
baseline=folder/'before-fit/Atelier'

def inspect():
    rows=[]
    for sign in (0,2,-2):
        mat=pose(sign)
        surface=Skin(bend(v,ix,w,mat),tri)
        for label,path in [('before',baseline),('after',stage)]:
            catalog=load(path/'catalog.json')
            for no in (14,16):
                mesh=next(r for r in catalog['meshes'] if r['id']==f'atelier-new{no}-Shirt-panel')
                d,sub=pack.readpart(path,mesh)
                x=bend(d[:,:3],d[:,8:12].astype(int),d[:,12:16],mat)
                # Compare opaque trim across both packs, excluding the sheer fill and buckles.
                sel=np.unique(np.vstack(sub[:2]))
                p=d[sel,:3]
                chest=(abs(p[:,0])<.124)&(p[:,1]<-.060)&(p[:,2]>.900)&(p[:,2]<1.060)
                arm=abs(p[:,0])>.18
                for region,mask in [('front',chest),('sleeve',arm)]:
                    di=confirmed(x[sel[mask][::4]],surface)*1000
                    rows.append([label,no,sign,region,len(di),*np.round(np.percentile(di,[0,50,90,100]),3),sum(di<-.6)])
                if no!=14 or not sign:continue
                faces=np.vstack(sub)
                p=d[faces,:3].mean(1)
                mask=(abs(p[:,0])>.07)&(abs(p[:,0])<.14)&(abs(p[:,1])<.045)&(p[:,2]>.95)&(p[:,2]<1.04)
                aa,bb,cc=x[faces[mask]].transpose(1,0,2)
                pts=np.vstack([(aa+bb+cc)/3,(aa+bb)/2,(aa+cc)/2,(bb+cc)/2])
                di=confirmed(pts,surface)*1000
                rows.append([label,no,sign,'armhole',len(di),*np.round(np.percentile(di,[0,50,90,100]),3),sum(di<-.6)])
    export('clearance.csv',[['release','no','pose','area','samples','min_mm','p50_mm','p90_mm','max_mm','inside_0.6mm']]+rows)
    for r in rows:
        if r[2]==0 or r[3]=='armhole' or r[-1]>0:print(*r)
if __name__=='__main__':inspect()
