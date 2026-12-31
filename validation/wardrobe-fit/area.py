from surface import *
from functools import lru_cache
from fit import priority,fabric
import sys
from refine import legpose
def deform(raw,q,buf,a,b,poses,rox):
    x,_,ix,w,t=readmesh(raw,q)
    if a:x+=delta(q,buf,'Foot_heel_deep' if rox else 'Foot_heel',len(x))*(a*.01)
    if b:x+=delta(q,buf,'Foot_heel2',len(x))*(b*.01)
    if poses is not None:
        matrices=poses[q['palette']]
        M=sum(matrices[ix[:,i],:3]*w[:,i,None,None] for i in range(4))
        x=np.einsum('ijk,ik->ij',M[:,:,:3],x)+M[:,:,3]
    return x,t
def area(x,t,probe):
    tri=x[t]
    a=norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]))
    d=probe.hit(tri.mean(1))[0]
    return 100*float(a[d<-.0015].sum())/max(.00000001,float(a.sum()))
def output(name,rows):
    with open(Z/name,'w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
def measure(s):
    rox=s==srcs[0]
    pack=(A/'StreamingAssets' if '--live' in sys.argv else Z/'final')/s/'Native'
    rig=json.loads(text(pack/'rig.json'));mesh=(pack/'meshes.rxb').read_bytes();sh=(pack/'shapes.rxb').read_bytes()
    by=views(cat(s));parts={q['id']:q for q in rig['parts']};heels={q['key']:(q['value'],q['second']) for q in rig['heels']}
    shoes=[k for k,it in by.items() if it['slot']=='Shoes']
    socks=[k for k,it in by.items() if it['slot']=='Stockings']
    for phase,poses in [('rest',None),('leg_bend',legpose(rig))]:
        @lru_cache(None)
        def skin(a,b):
            v,t=deform(mesh,parts['skin'],sh,a,b,poses,rox)
            if a or b:t=t[v[t,1].min(1)<(.94 if rox else .72)]
            return Skin(v,t)
        @lru_cache(None)
        def garment(k,a,b):
            return deform(mesh,parts[k],sh,a,b,poses,rox)
        @lru_cache(None)
        def risk(k,a,b):
            return round(area(*garment(k,a,b),skin(a,b)),4)
        for k,q in parts.items():
            if k not in by or by[k]['slot'] not in fabric:continue
            it=by[k];a,b=heels.get(k,(0,0))
            out.append(dict(source=s,phase=phase,part=k,name=it['name'],slot=it['slot'],a=a,b=b,area_percent=risk(k,a,b)))
        for k in shoes:
            a,b=heels[k]
            for m in socks:
                pairs.append(dict(source=s,phase=phase,shoe=k,sock=m,a=a,b=b,shoe_skin_area_percent=risk(k,a,b),sock_skin_area_percent=risk(m,a,b)))
        print(s,phase,len(shoes)*len(socks),'pairs',flush=True)
        skin.cache_clear();garment.cache_clear();risk.cache_clear()
out=[];pairs=[]
for s in srcs:measure(s)
output('area-risk.csv',out);output('shoe-sock.csv',pairs)

