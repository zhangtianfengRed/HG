from surface import *
import shutil
f=P/'服装资源明细.csv'
dst=Z/'before'/P.name/f.name
dst.parent.mkdir(exist_ok=True,parents=True)
if not dst.exists():shutil.copyfile(f,dst)
old=list(csv.reader(open(f,encoding='utf-8-sig',newline='')))
for s in srcs:
    path=A/'StreamingAssets'/s/'Native'
    pack=json.loads(text(path/'rig.json'));look=json.loads(text(path/'look.json'));c=cat(s)
    main={t['id'] for t in c['textures']};mats={m['id']:m for m in look['materials']+c['materials']}
    prefix='recreation/Recovered/Assets/StreamingAssets/'+s+'/'
    table={r['id']:r for r in csv.DictReader(open(Z/(s+'-native.csv'),encoding='utf-8-sig'))}
    rows=[old[0]]
    for q in pack['parts'][:2]:
        k=q['id']
        for index,id in enumerate(q['mats']):
            m=mats[id]
            rec=prefix+('' if m['baseTex'] in main else 'Native/')+'textures.rxb#'+m['baseTex']
            rows.append([s,'原配角色 / '+pack['title']+' / '+k,table[k]['mesh'],prefix+'Native/rig.json#'+k,prefix+'Native/meshes.rxb#'+k,index,m['name'],m['baseTex'],'|'.join(m[x] for x in ['bump','alpha','metal','emit'] if m[x]),id,rec if m['baseTex'] else '','原配角色 · 身体和脸单列'])
    with open(Z/(s+'-base-rows.csv'),'w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
    print(s,len(rows)-1)
    previous=list(csv.reader(open(P.parent/s.lower()/'validation/source-rows.csv',encoding='utf-8-sig',newline='')))
    assert [q for q in old if q and q[0]==s]==previous[1:],'local slot records changed'

