"""Run in validation/wardrobe-fit. Inputs are immutable. Writes only final/, CSV and JSON here."""
from surface import *
from refine import faces,follow_skin,legpose,bend
import shutil,time
from functools import lru_cache
priority=('Bra','Underwear','Shoes','Stockings')
fabric=priority+('Shirt','Skirt','Swimsuit','Outfit','Coat')
start=time.time()
results=[]
def score(d):
    return float(np.mean(np.minimum(np.maximum(.001-d,0),.022)**1.4))
def weld_smooth(x,t):
    _,idx=np.unique(np.rint(x*100000).astype(np.int32),axis=0,return_inverse=True)
    idx=idx.ravel()
    a,b,c=idx[t].T
    i=np.concatenate([a,b,c,b,c,a]);j=np.concatenate([b,c,a,a,b,c])
    m=int(idx.max())+1
    count=np.bincount(idx)
    linked=np.maximum(np.bincount(i,minlength=m),1)
    def smooth(d,level=.34):
        v=np.stack([np.bincount(idx,p)/count for p in d.T],1)
        avg=np.stack([np.bincount(i,p[j],minlength=m)/linked for p in v.T],1)
        return (v+(avg-v)*level)[idx]
    return smooth
def fit(surface,x,t,gap,limit):
    shift=np.zeros_like(x)
    smooth=weld_smooth(x,t)
    for step in range(4):
        d,n,_=surface.hit(x+shift)
        # Local corrections only. Leave tucked ends and intentionally collapsed decoration in place.
        move=np.clip(gap-d,0,limit)*np.clip((d+max(.028,limit+.009))/.009,0.,1.)
        shift+=n*move[:,None]
        shift=smooth(shift,.48 if step<2 else .11)
        shift*=np.minimum(1,limit/np.maximum(norm(shift),1e-9))[:,None]
    return shift
def foot_shapes(x,tri,surface,deltas):
    # For stocking meshes which ship without foot morphs transfer the two fields from the matching foot.
    ref=surface.v
    toes=np.flatnonzero(ref[:,1]<.24)
    lower=np.flatnonzero(x[:,1]<.21)
    smooth=weld_smooth(x,tri)
    output=[np.zeros_like(x) for _ in deltas]
    for r in range(0,len(lower),240):
        rows=lower[r:r+240]
        diff=x[rows,None]-ref[None,toes]
        d=np.einsum('ijk,ijk->ij',diff,diff)
        i=np.argpartition(d,4,axis=1)[:,:4]
        a=1/(.000002+np.take_along_axis(d,i,axis=1))
        a=a/a.sum(1,keepdims=True)
        for buf,delta in zip(output,deltas):
            buf[rows]=np.einsum('ij,ijk->ik',a,delta[toes[i]])
    return [smooth(smooth(y,.55),.4) for y in output]
def run(s,oldBody):
    pack,rig,mesh,sh=data(s);c=cat(s);by=views(c);rox=s==srcs[0]
    oldRaw=(A/'StreamingAssets'/s/'meshes.rxb').read_bytes()
    oldQ={q['id']:q for q in c['meshes']}
    skin=rig['parts'][0];v,_,si,sw,t=readmesh(mesh,skin)
    pose=legpose(rig);si=np.array(skin['palette'])[si]
    posed_body=Skin(bend(v,si,sw,pose),t)
    body=Skin(v,t)
    heels={h['key']:h['value'] for h in rig['heels']}
    rig['heels']=[]
    rig['bareFloor']=float(v[:,1].min())
    ht=t[v[t,1].min(1)<.24]
    if not rox:
        alt=Z/'options'/s
        altQ={q['id']:q for q in json.loads(text(alt/'rig.json'))['parts']}
        altRaw=(alt/'meshes.rxb').read_bytes();altSh=(alt/'shapes.rxb').read_bytes()
        best={row[1]:row[3] for _,key,rows in json.loads(text(Z/'options/scores.json')) if key=='(Wear bra)Breasts_Cow' for row in rows}
    @lru_cache(maxsize=16)
    def shoe(a,b):
        y=v+delta(skin,sh,'Foot_heel_deep' if rox else 'Foot_heel',len(v))*a*.01
        if b:y+=delta(skin,sh,'Foot_heel2',len(v))*b*.01
        return Skin(y,ht,.00135)
    dest=Z/'final'/s/'Native';dest.mkdir(parents=True,exist_ok=True)
    morphBuf=bytearray(sh)
    fields=['Foot_heel_deep'] if rox else ['Foot_heel','Foot_heel2']
    footDeltas=[delta(skin,sh,key,len(v)) for key in fields]
    for name in ['look.json','textures.rxb']:shutil.copyfile(pack/name,dest/name)
    out=bytearray(mesh)
    for ii,q in enumerate(rig['parts'][2:]):
        if ii%70==0:print(s,ii,round(time.time()-start,1),flush=True)
        k=q['id'];it=by[k];slot=it['slot']
        x,_,ix,w,tri=readmesh(mesh,q);orig=x.copy()
        assert len(tri)
        target=body
        a=b=0
        method='source'
        if slot=='Shoes' or (slot=='Stockings' and not q['shapes'] and x[:,1].min()<.003):
            if rox:a,b=heels.get(it['key'],0),0
            else:
                # Choose among the source foot morphs. Use toe and sole samples, not the boot shaft.
                points=sample(x,tri,1800)
                points=points[points[:,1]<.14]
                def loss(a,b):
                    d=shoe(a,b).hit(points)[0]
                    return score(d)+float(np.mean(np.maximum(np.minimum(d,.04)-.010,0)))*.009
                _,a,b=min((loss(a,b),a,b) for a in (0,50,100) for b in (0,50,100))
            rig['heels'].append(dict(key=k,shape='Foot_heel_deep' if rox else 'Foot_heel',value=a,second=b,sock=slot=='Stockings'))
            method+=' heel %g/%g'%(a,b)
            if slot=='Shoes':target=shoe(a,b) if x[:,1].max()<.20 else Skin(shoe(a,b).v,t)
            elif a or b:target=Skin(shoe(a,b).v,t)
        cap=6000 if slot in priority else 1600
        base=sample(orig,tri,cap)
        d0=body.hit(base)[0]
        before=target.hit(base)[0] if body is not target else d0
        if not rox and (k in best or slot=='Stockings'):
            z=readmesh(altRaw,altQ[k])[0]
            if best.get(k):z+=delta(altQ[k],altSh,best[k],len(z))
            if not np.allclose(z,x,atol=.00001) and score(target.hit(sample(z,tri,cap))[0])<score(before):
                x=z;method+=' variant '+(best.get(k) or 'base')
        maximum=0.
        d=target.hit(sample(x,tri,cap))[0] if not np.array_equal(x,orig) else before
        if slot in fabric and np.any((d<.002)&(d>-.025)):
            gap,limit={'Bra':(.0016,.010),'Underwear':(.00135,.009),'Stockings':(.00115,.008),'Shoes':(.0033,.012)}.get(slot,(.0025,.009))
            if not rox and np.mean(d<-.005)>.03 and slot not in ('Bra','Underwear','Shoes'):
                limit=.036 if it['name'].startswith('MeroNurse_') else .019
            step=fit(target,x,tri,gap,limit)
            changed=target.hit(sample(x+step,tri,cap))[0]
            if score(changed)<score(d) and (changed<-.0015).sum()<=(d<-.0015).sum():
                x+=step;method+=' clearance';maximum=norm(step).max()*1000;d=changed
        extra=0.;bendBefore=bendAfter=''
        if slot in fabric and np.any(d<-.001):
            y=faces(target,x,tri,weld_smooth(x,tri),.007)
            if y is not x:
                trial=target.hit(sample(y,tri,cap))[0]
                if (trial<-.0015).sum()<=(d<-.0015).sum() and score(trial)<=score(d)*1.05:
                    extra=norm(y-x).max()*1000;x=y;d=trial;method+=' faces'
        if slot in ('Underwear','Swimsuit','Bra') and not a and not b:
            answer=follow_skin(body,v,t,si,sw,posed_body,x,tri,pose,q,ix,w)
            if answer:
                q['palette'],encoded,bendBefore,bendAfter=answer
                assert len(q['palette'])<=256 and len(encoded)==len(x)*20
                startW=q['offset']+4+len(x)*20
                out[startW:startW+len(encoded)]=encoded
                method+=' reweight'
        if 'sole' in q or slot=='Shoes' or ('heel' in method and slot=='Stockings'):q['sole']=float(x[:,1].min())
        if slot=='Stockings' and not q['shapes']:
            for key,dd,val in zip(fields,foot_shapes(x,tri,target,footDeltas),[a,b]):
                x-=dd*(val*.01)
                q['shapes'].append(dict(name=key,offset=len(morphBuf)))
                morphBuf.extend(dd.astype('<f4').tobytes())
            method+=' heel transfer'
        p=q['offset']+4;out[p:p+len(x)*12]=x.astype('<f4').tobytes()
        old,_,_,_,oldtri=readmesh(oldRaw,oldQ[k])
        oldd=oldBody.hit(sample(old,oldtri,cap))[0]
        row=dict(source=s,part=k,key=it['key'],name=it['name'],slot=slot,vertices=len(x),old_samples=len(oldd),
                 old_inside=int((oldd<-.0015).sum()),samples=len(d),native_flat_inside=int((d0<-.0015).sum()),
                 native_posed_inside=int((before<-.0015).sum()),final_inside=int((d<-.0015).sum()),method=method,max_local_mm=round(maximum,3),max_face_mm=round(extra,3),bend_before_pct=bendBefore,bend_after_pct=bendAfter)
        results.append(row)
    (dest/'rig.json').write_text(json.dumps(rig,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    (dest/'meshes.rxb').write_bytes(out)
    (dest/'shapes.rxb').write_bytes(morphBuf)
    shoe.cache_clear()
if __name__=='__main__':
    v,n,w,ix,t,m,bp=parse('Selestia_body');oldBody=Skin(current(v,m),t)
    for s in srcs:run(s,oldBody)
    with open(Z/'fit-results.csv','w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(results[0]));writer.writeheader();writer.writerows(results)
    summary=[]
    for s in srcs:
        for slot in list(priority)+['outer','other']:
            rows=[q for q in results if q['source']==s and (q['slot']==slot or (slot=='outer' and q['slot'] in fabric[4:]) or (slot=='other' and q['slot'] not in fabric))]
            summary.append(dict(source=s,slot=slot,count=len(rows),adjusted=sum(int(q['max_local_mm']>0 or q['max_face_mm']>0) for q in rows),
                        **{k:sum(q[k] for q in rows) for k in ('old_samples','old_inside','samples','native_flat_inside','native_posed_inside','final_inside')}))
    (Z/'fit-summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    print(len(results),'parts',round(time.time()-start,1),'s')

