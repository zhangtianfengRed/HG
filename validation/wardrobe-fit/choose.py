from surface import *
s=srcs[1];pack,rig,raw,sh=data(s)
alt=Z/'options'/s
sm=json.loads(text(alt/'rig.json'));rt=(alt/'meshes.rxb').read_bytes();st=(alt/'shapes.rxb').read_bytes()
by=views(cat(s));target={x['id']:x for x in rig['parts']}
body=sm['parts'][0];v,_,_,_,f=readmesh(rt,body)
def shap(q,key,pts,amount=1.0):
 return pts+amount*delta(q,st,key,len(pts)) if key else pts
def options(q):
 return ['']+[p['name'] for p in q['shapes'] if re.search('breasts?_((small)|(cow)|(big)|(normal)|(flat))|bust (up|down)',p['name'],re.I)]
def score(d,close):
 d=np.minimum(.040,d)
 risk=np.mean(np.maximum(0,np.minimum(.025,.001-d))**1.5)*1000
 return risk+float(np.maximum(d-.009,0).mean())*(1.2 if close else .1)
results=[]
for variant in ['', '(Wear bra)Breasts_Normal','(Wear bra)Breasts_Cow','(Wear bra)Breasts_Big','(No bra)Breasts_Small']:
 skin=shap(body,variant,v)
 b=Skin(skin,f)
 metrics=[]
 for q in sm['parts'][2:]:
    it=by[q['id']]
    if it['slot'] not in ['Shirt','Bra','Outfit','Coat']:continue
    x,_,_,_,t=readmesh(rt,q)
    if x[:,1].max()<.78:continue
    li=[]
    for k in options(q):
        p=shap(q,k,x)
        pp=sample(p,t,2100)
        pp=pp[(pp[:,1]>.76)&(pp[:,1]<1.01)&(np.abs(pp[:,0])<.135)]
        if not len(pp):continue
        d=b.hit(pp)[0]
        li.append([score(d,it['slot']=='Bra'),k,round(float(np.mean(d<-.0015)*100),1)])
    if li:
        a=min(li)
        metrics.append([it['name'],q['id'],*a,it['slot']])
 overall=sum(r[2]*(2 if r[-1]=='Bra' else 1) for r in metrics)
 print(variant,round(overall,3),[(r[0],r[3],r[4]) for r in metrics if r[-1]=='Bra'],flush=True)
 results.append((overall,variant,metrics))
(Z/'options/scores.json').write_text(json.dumps(results,ensure_ascii=False),encoding='utf-8')

