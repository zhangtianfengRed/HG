"""Data and catalog verification. --index explicitly publishes the CSV rows after a backup check."""
import csv,hashlib,sys,itertools
from pack import load, readpart, target
from model import here, A, cat, np, bones, Path
from collections import Counter

root=here.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):
    with p.open('r',encoding='utf-8-sig',newline='') as f:return list(csv.reader(f))
def write(p,table):
    with p.open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(table)
def by(items,key='id'):
    data={i[key]:i for i in items}
    assert len(data)==len(items)
    return data

book=load(target/'looks.json')['looks']
c=load(target/'catalog.json')
items=by(c['items'],'key');meshes=by(c['meshes'])
styles=by(load(target/'Urp/materials.json')['profiles'])
assert styles.keys()==by(c['materials']).keys()
assert len(items)==78+55+3 and len(meshes)==98+52+3 and len(book)==14+10+1
assert all((A/'Resources/ManakaToon'/(s['shader'].replace('/','_')+'.mat')).exists() for s in styles.values())
assert set(p['shader'] for p in styles.values())=={'lilToon','Hidden/lilToonTransparent'}
assert all(not i.get('actions') for i in items.values())
assert all(load(target/'Appearance/follow.json')['baseline'][k]==n for k,n in enumerate([-.27,100,100]))
allmats={};allmeshes={}
for name in {p['supplier'] for p in meshes.values()}:
    data=cat(name)
    if name=='HypnoWorker':
        shop=cat(name+'/Shop')
        for section in ['meshes','materials']:data[section]+=shop[section]
    assert data['bones']==bones
    allmats[name]=by(data['materials']);allmeshes[name]=by(data['meshes'])
assert len(bones)==78
assert all(i['slot'] not in ['Hair','Effect','Tool','HandR','HandL'] for i in items.values())
for j,row in enumerate(book,1):
    single=[items[p['key']] for p in row['pieces']]
    slots=[i['slot'] for i in single]
    if row['key']=='atelier-new17':
        assert sorted(slots)==['Shoes','Stockings']
        assert len(items[row['key']]['parts'])==3
    else:assert all(slots.count(s)==1 for s in ('Shirt','Skirt','Stockings'))
    assert [i['slot'] for i in row['pieces'] if i['optional']]==(['Stockings'] if j in [5,6,7] else [])
    assert {p for i in row['pieces'] if not i['optional'] for p in items[i['key']]['parts']}==set(items[row['key']]['parts'])
check=0
for combination in itertools.product(*[[set(i['parts']) for i in items.values() if i['slot']==s] for s in ['Shirt','Skirt','Stockings']]):
    assert len(set.union(*combination))==sum(map(len,combination))
    check+=1
print('Disjoint references for',check,'upper/lower/stocking combinations')
offset=verts=faces=0
for k,mesh in meshes.items():
    src=mesh['supplier']
    assert set(mesh['mats'])<=allmats[src].keys()
    if mesh['original']:
        ref=allmeshes[src][mesh['original']]
        assert len(ref['mats'])==len(mesh['mats'])
        continue
    assert mesh['offset']==offset
    offset+=mesh['length']
    d,t=readpart(target,mesh)
    assert np.isfinite(d).all() and np.allclose(d[:,12:16].sum(1),1,atol=1e-5)
    assert d[:,8:12].min()>=0 and d[:,8:12].max()<78
    assert np.vstack(t).min()>=0 and np.vstack(t).max()<len(d)
    verts+=len(d);faces+=len(np.vstack(t))
assert offset==(target/'meshes.rxb').stat().st_size
for it in items.values():
    for variant in it['variants']:
        for ch in variant['changes']:
            part=meshes[ch['part']]
            assert ch['part'] in it['parts'] and 0<=ch['index']<len(part['mats'])
            assert ch['mat'] in allmats[part['supplier']]
print('New and subdivided panels:',verts,'vertices',faces,'triangles;',len(styles),'material profiles')
print('Source geometry references:',sum(bool(m['original']) for m in meshes.values()))
index=rows(root/'服装资源明细.csv');table=[index[0]]
for no,slot,mesh,source,key,old,j,ident,variant,tint,gate in rows(here/'逐槽.csv')[1:]:
    part=meshes[mesh]
    assert part['supplier']==source and part['mats'][int(j)]==ident
    rel='recreation/Recovered/Assets/StreamingAssets/'
    material=allmats[source][ident]
    model=rel+(source+('/Shop' if old.startswith('hw:') else '') if part['original'] else 'Atelier')+'/meshes.rxb#'+(old if part['original'] else mesh)
    piece,=[i for i in items.values() if i['slot']==slot and mesh in i['parts']]
    table.append(['Atelier',piece['name'],source+' / '+key+' / '+old,
        rel+'Atelier/catalog.json#'+mesh,model,j,ident,material.get('baseTex',''),
        ','.join(material[t] for t in ('bump','alpha','emit','metal') if material.get(t)),
        rel+source+'/Urp/materials.json#'+ident,'','本地分件 · '+(variant or '原款')+' '+tint])
assert len(table)==1+180+131+8
assert table[:181]==rows(here/'additions/before/inventory.csv')
files=[f for f in target.rglob('*') if f.is_file()]+[Path(str(target)+'.meta'),A/'Restored/SourceWardrobe.cs',A/'Restored/SourceWardrobeLocal.cs']
for f in files:
    if f.suffix!='.meta':assert Path(str(f)+'.meta').exists()
manifest=[['path','sha256']]+[[f.relative_to(A).as_posix(),sha(f)] for f in sorted(files)]
if '--index' in sys.argv:
    dest=root/'服装资源明细.csv'
    old=here/'before'/root.name/dest.name
    assert [r for r in index if r[0]!='Atelier']==rows(old)
    write(here/'inventory.csv',table)
    write(here/'manifest.csv',manifest)
    with dest.open('wb') as f:
        f.write(old.read_bytes())
        f.write((here/'inventory.csv').read_bytes().split(b'\n',1)[1])
assert manifest==rows(here/'manifest.csv')
assert table[1:]==[r for r in rows(root/'服装资源明细.csv') if r[0]=='Atelier']
print('Catalog, materials, variants, model data,',len(table)-1,'inventory rows and hashes OK.')
