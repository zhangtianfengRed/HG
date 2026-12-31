"""Static data checks only. Run from validation/wardrobe-fit with --live to read the installed copies."""
from surface import *
import sys,zlib,tree_sitter as ts,tree_sitter_c_sharp as cs
parser=ts.Parser(ts.Language(cs.language()))
live='--live' in sys.argv
report={'live':live,'syntax':[],'protected':{},'sources':{}}
for f in ['SourceWardrobe.cs','SourceWardrobeActor.cs','SourceWardrobeAppearance.cs','GearLab.cs','MissionsPreview.cs']:
 path=(A/'Restored' if live or f=='MissionsPreview.cs' else Z/'review')/f
 root=parser.parse(path.read_bytes());assert not root.root_node.has_error,f
 report['syntax'].append(f)
for row in csv.DictReader(open(P/'validation/mission-probe/protected-before.csv',encoding='utf-8-sig')):
    p=Path(row['Path']);assert digest(p)==row['Hash'].lower()
    report['protected'][p.name]=digest(p)
assert len(report['protected'])==4
assert len(bones)==len(set(bones))==78 and all(bones)
for s in srcs:
 c=cat(s);by=views(c)
 pack=(A/'StreamingAssets' if live else Z/'final')/s/'Native'
 meta=json.loads(text(pack/'rig.json'));look=json.loads(text(pack/'look.json'))
 assert c['bones']==bones
 rig=meta['joints'];drives=[x['drive'] for x in rig if x['drive']]
 assert set(drives)<=set(bones) and len(set(drives))==len(drives)
 assert set(['Hips','Spine','Chest','Neck','Head','Hand_L','Hand_R','UpperLeg_R','LowerLeg_L','Foot_L','Foot_R'])<=set(drives)
 for i,j in enumerate(rig):
    assert -1<=j['parent']<i and abs(np.linalg.norm(j['rot'])-1)<.0001 and min(j['scale'])>0
    assert all(np.isfinite(j['pos']+j['rot']+j['scale']))
 items={it['key']:it for it in c['items']}
 assert set(meta['starter'])<=set(items) and items[meta['hair']]['slot']=='Hair'
 mats={m['id']:m for m in look['materials']+c['materials']};images={x['id'] for x in look['textures']+c['textures']}
 for m in look['materials']:
    for prop in ['baseTex','bump','metal','alpha','emit']:assert not m[prop] or m[prop] in images
 with open(pack/'textures.rxb','rb') as f:
    for im in look['textures']:
        assert f.tell()==im['offset']
        assert len(zlib.decompress(f.read(im['length']),-15))==im['size']
    assert not f.read(1)
 mesh=(pack/'meshes.rxb').read_bytes();sh=(pack/'shapes.rxb').read_bytes()
 parts={q['id']:q for q in meta['parts']};assert len(parts)==len(meta['parts'])
 assert set(parts)=={k for k,it in by.items() if not it['floor']}|{'face','skin'}
 byid={q['id']:q for q in c['meshes']}
 refs={x['id']:x for x in csv.DictReader(open(Z/(s+'-native.csv'),encoding='utf-8-sig'))}
 floors={k for k,it in by.items() if it['floor']}
 assert set(byid)==set(by)
 heels={h['key']:h for h in meta['heels']}
 assert {k for k,it in by.items() if it['slot']=='Shoes'}=={k for k,h in heels.items() if not h['sock']}
 assert all(0<=h['value']<=100 and 0<=h['second']<=100 and np.isfinite(parts[k]['sole']) for k,h in heels.items())
 pos=0;regions=[];amount=0;multiple=[];V={}
 for k,q in parts.items():
    assert q['offset']==pos
    v,uv,idx,w,t=readmesh(mesh,q)
    n=len(v);V[k]=n;amount+=n;assert int(refs[k]['verts'])==n
    pos+=q['length']
    assert np.isfinite(v).all() and np.isfinite(uv).all() and np.abs(v).max()<12,(s,k,v.min(0),v.max(0))
    assert np.isfinite(w).all() and w.min()>=0 and np.allclose(w.sum(1),1,atol=1e-4)
    assert t.min()>=0 and t.max()<n and idx.max()<len(q['palette'])<=256
    assert min(q['palette'])>=0 and max(q['palette'])<len(rig)
    assert set(q['mats'])<=set(mats)
    sub=struct.unpack_from('<i',mesh,q['offset']+4+n*40)[0]
    assert sub<=len(q['mats']),(k,sub)
    if sub<len(q['mats']):multiple.append(k)
    if k in byid:assert byid[k]['mats']==q['mats']
    if k in ('skin','face') or by[k]['slot'] not in ('Shirt','Skirt','Swimsuit','Outfit','Coat','Shoes','Stockings','Bra','Underwear'):
        assert hashlib.sha256(mesh[q['offset']:pos]).hexdigest()==refs[k]['sha256'],k
    shapes=q['shapes'];assert len(set(z['name'] for z in shapes))==len(shapes)
    for morph in shapes:
        start=morph['offset'];regions.append((start,start+n*12))
        assert np.isfinite(np.frombuffer(sh,'<f4',n*3,start)).all()
    if k in by and by[k]['slot']=='Stockings':
        shapeNames=[u['name'].lower().replace('mesh','') for u in shapes]
        for suffix in (['foot_heel_deep'] if s==srcs[0] else ['foot_heel','foot_heel2']):
            assert sum(x.endswith(suffix) for x in shapeNames)==1,(k,suffix,shapeNames)
 assert pos==len(mesh)
 pos=0
 for start,end in sorted(regions):assert pos==start;pos=end
 assert pos==len(sh)
 for clip in c['animations']:
    if clip.get('face'):assert clip['face'] in [u['name'] for u in parts['face']['shapes']]
    for t in clip.get('tracks',[]):assert V[t['part']]==len(t['weights'])
 for clip in c.get('local',[]):assert V[clip['part']]*12*clip['frames']==clip['length']
 for it in items.values():
    for variant in it.get('variants',[]):
        for ch in variant['changes']:
            if ch['part'] not in floors:assert ch['mat'] in mats and ch['index']<len(parts[ch['part']]['mats'])
 summary=dict(actor=meta['title'],joints=len(rig),links=len(drives),parts=len(parts),vertices=amount,wearable_parts=len(parts)-2,
             floor_parts=len(floors),shoes=sum(not x['sock'] for x in heels.values()),stockings=sum(q['slot']=='Stockings' for q in by.values()),
             shapes=len(regions),additionalMaterials=len(look['materials']),additionalTextures=len(look['textures']),multiPass=multiple,
             hashes={name:digest(pack/name) for name in ['rig.json','look.json','meshes.rxb','shapes.rxb','textures.rxb']})
 if live:
    for name,sha in summary['hashes'].items():assert sha==digest(Z/'final'/s/'Native'/name)
 report['sources'][s]=summary
 print(s,'passed',len(parts),amount,len(regions),flush=True)
(Z/('live-check.json' if live else 'staged-check.json')).write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')

