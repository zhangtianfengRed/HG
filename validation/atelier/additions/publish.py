"""Verify a staged extension and optionally publish only the changed pack files."""
from pathlib import Path
from hashlib import sha256
import json,csv,sys,shutil
folder=Path(__file__).resolve().parent
old=folder/'before/Atelier'
stage=folder/'stage'
live=folder.parents[2]/'recreation/Recovered/Assets/StreamingAssets/Atelier'
def load(path):return json.loads(path.read_bytes())
def read(path):return list(csv.reader(path.open(encoding='utf-8-sig',newline='')))
def key(path):return sha256(path.read_bytes()).digest()
def check(path):
    for src in old.rglob('*'):
        if src.is_dir():continue
        dst=path/src.relative_to(old)
        if src.suffix=='.json':
            a=load(src);b=load(dst)
            for name,value in a.items():
                assert (b[name][:len(value)] if isinstance(value,list) else b[name])==value,(src,name)
        elif src.suffix=='.rxb':
            with dst.open('rb') as f:assert f.read(src.stat().st_size)==src.read_bytes()
        else:assert key(src)==key(dst)
    c=load(path/'catalog.json')
    meshes={r['id']:r for r in c['meshes']}
    items={r['key']:r for r in c['items']}
    assert len(items)==136 and len(meshes)==153
    sets=[x for x in items.values() if x['slot']=='Set' and x['key'].startswith('atelier-new')]
    assert len(sets)==11
    last=folder/'before-fit/Atelier'
    prev=load(last/'catalog.json')
    assert all(row==items[row['key']] for row in prev['items'] if not row['key'].startswith(('atelier-new14','atelier-new16')))
    assert all(row in c['materials'] for row in prev['materials'])
    for filename in ('Urp/materials.json','Appearance/profiles.json'):
        existing=load(path/filename)['profiles']
        assert all(row in existing for row in load(last/filename)['profiles'])
    for m in prev['meshes']:
        if m['id'].startswith(('atelier-new14-','atelier-new16-')):continue
        new=meshes[m['id']]
        assert m['mats']==new['mats'] and new['original']==m['original']
        if m['original']:continue
        for data,r,key1,key2 in [('meshes.rxb',None,'offset','length'),('Appearance/follow.rxb','Appearance/follow.json','offset','end')]:
            def segment(root,mesh):
                part=mesh if not r else next(x for x in load(root/r)['parts'] if x['id']==mesh['id'])
                with (root/data).open('rb') as f:
                    f.seek(part[key1])
                    return f.read(part[key2]-(part[key1] if r else 0))
            assert segment(last,m)==segment(path,new),m['id']
    print('Existing unrelated garment data and swatches preserved.')
    print('Retained original 14 looks, 78 entries, binding data, profiles, materials, binary prefixes and metadata.')
    for s in sets:
        slots=[i for i in items.values() if i['key'].startswith(s['key']+'-')]
        assert len(set(i['slot'] for i in slots))==len(slots)
        assert sorted(sum([i['parts'] for i in slots],[]))==sorted(set(s['parts']))
        if s['key']=='atelier-new17':
            assert {i['slot'] for i in slots}=={'Stockings','Shoes'}
            assert sorted(meshes[k]['original'] for k in s['parts'])==['','','r452089']
            continue
        for slot in ['Shirt','Skirt','Stockings']:
            piece=next(i for i in slots if i['slot']==slot)
            assert all(k in s['parts'] for k in piece['parts'])
            if slot=='Stockings':
                sources=[meshes[k]['original'] for k in piece['parts'] if meshes[k]['original']]
                assert sources
                print(s['key'],sources,len(piece['parts']),'stocking panel(s)')
            else:assert all(meshes[k]['supplier']=='Atelier' and not meshes[k]['original'] for k in piece['parts'])
    audit=read(folder/'samples.csv')[1:]
    assert len(audit)==89 and all(int(r[3])==0 for r in audit)
    layers=read(folder/'layers.csv')[1:]
    assert len(layers)==5 and all(int(r[-1])==0 and float(r[2])>0 for r in layers)
    print('10 complete additions plus one separate two-piece stocking/boot combination.')
if __name__=='__main__':
    check(stage)
    targets=[(old/f.relative_to(stage),f,live/f.relative_to(stage)) for f in stage.rglob('*') if f.is_file()]
    for name in ['逐槽.csv','衣柜.csv','组合.csv','材质.csv']:
        before=folder/'before'/name
        assert read(before)==read(folder/name)[:len(read(before))]
        targets.append((before,folder/name,folder.parent/name))
    if '--publish' in sys.argv:
        for a,b,d in targets:
            rel=a.relative_to(folder/'before')
            prev=folder/'before-fit'/(rel if len(rel.parts)>1 else Path('validation/atelier')/rel)
            allowed=[key(a),key(b),key(folder/'first-pass'/rel),key(prev)]
            if (folder/'pre-winding'/rel).is_file():allowed.append(key(folder/'pre-winding'/rel))
            assert key(d) in allowed,d
        for a,b,d in targets:
            if key(b)!=key(d):shutil.copyfile(b,d)
    for a,b,d in targets:assert key(d)==key(b),d
    print('Live file digests match the checked staging data.')
