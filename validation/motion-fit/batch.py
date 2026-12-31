"""Generate a conservative per-mesh contact table using the live wardrobe recipes."""
from fit import *
from collections import defaultdict,Counter
sys.path.insert(0,str(D.parent/'gear-prefabs'))
import wardrobe as g

def opaque(mat):
    s=mat['surface'];p=mat.get('profile',{})
    if Path(mat['template']).name not in ('Hidden_lilToonOutline.mat','lilToon.mat'):return False
    if s.get('transparent') or s.get('alpha') or s.get('maskMode') or s['color'][3]<.999:return False
    numbers={item['key']:item['value'] for item in p.get('numbers',[])}
    if numbers.get('_DstBlend',0)!=0 or numbers.get('_SrcBlend',1)!=1:return False
    if s.get('queue',-1)>=2450 and '_DstBlend' not in numbers:return False
    if any(o['key']=='_Color' and o['value'][3]<.999 for o in p.get('colors',[])):return False
    if any(x['key'] in ('_AlphaMaskMode','_UseDissolve','_UseAlphaMask','_UseGlitterMask','_AsOverlay','_TransparentMode') and x['value'] for x in p.get('numbers',[])):return False
    if any('alphamask' in str(x).lower() and x.get('id') for x in p.get('maps',[])):return False
    return True

def inventory():
    g.collect()
    room={}
    code=(A/'Restored/SourceWardrobeLocal.cs').read_text(encoding='utf-8').split('switch(item.parts')[1].split('default:')[0]
    for segment,slot in re.findall(r'((?:\s*case "[^"]+":)+)return "([^"]+)";',code):
        for k in re.findall(r'case "([^"]+)"',segment):room[k]=slot
    slots={'Skirt','Shirt','Coat','Outfit','Bra','Underwear','Swimsuit','Stockings','Gloves'}
    materials=defaultdict(lambda:defaultdict(set));wanted={};states=set()
    for s in g.sources[:-1]:
        for item in g.catalogs[s]['localItems']:
            if item.get('floor'):continue
            key=item['key']
            recipe=g.recipes[g.path(g.R/'GearWear'/s/'Local'/(g.safe(key)+'.gearwear'))]
            for node in recipe['parts']:
                part=node['id'];path=node['mesh']
                supplier=g.mesh[s][part].get('supplier') or s
                for idx,mat in enumerate(node['mats']):materials[path][idx].add(mat)
                for variant in item.get('variants',[]):
                    for change in variant.get('changes',[]):
                        if change['part']==part:materials[path][change['index']].add(g.material(supplier,change['mat']))
                slot=room.get(part.removesuffix('_alt'),item['slot']) if s=='LoveRoom' else item['slot']
                if item['slot']=='Set' or (s=='LoveRoom' and len(item['parts'])>1):continue
                if slot in slots:wanted[path]=(s,slot,item['name'])
                if item.get('idle') or key in {p['key'] for p in g.states[s].get('pairs',[])}:states.add(path)
    return wanted,materials,states

def restricted_faces(r,slots):
    masks={k for k,items in slots.items() if not all(opaque(g.recipes[m]) for m in items)}
    if not slots or len(masks)==len(slots):return True
    part=r['part']
    src=S/r['source']/('Shop' if part['id'].startswith('hw:') else '')/'meshes.rxb'
    with src.open('rb') as f:
        f.seek(part['offset'])
        def integer():return int.from_bytes(f.read(4),'little')
        f.seek(integer()*40,1)
        n=integer()
        if set(slots)!=set(range(n)):return True
        if not masks:return None
        flags=[]
        for k in range(n):
            count=integer()
            flags.append(np.full(count//3,k in masks,bool))
            f.seek(4*count,1)
        assert f.tell()==part['offset']+part['length']
        return np.concatenate(flags)

def pack(r,solution):
    move,morph,pin,ii,bb,ff,f,*_=solution
    # Vertex indices and float32 values. Morph records are sparse by axis.
    changed=morph[:,None] & np.any(abs(ff-f)>1.e-8,axis=2)
    block=bytearray(struct.pack('<iiii',len(move),int(move.sum()),int(changed.sum()),int(pin.sum())))
    for k in np.flatnonzero(move):
        block+=struct.pack('<i4B4f',k,*ii[k],*bb[k])
    for k,axis in zip(*np.where(changed)):
        block+=struct.pack('<iB3f',k,axis,*ff[k,axis])
    block+=np.flatnonzero(pin).astype('<i4').tobytes()
    return block

def main():
    wanted,mats,states=inventory()
    rows=[];blocks={}
    cache=D/'results';cache.mkdir(exist_ok=True)
    for path,(s,slot,name) in sorted(wanted.items(),key=lambda kv:('r452527.' not in kv[0],kv[0])):
        r=g.recipes[path]
        allm=set().union(*mats[path].values())
        row=[s,slot,name,path,len(allm)]
        if path in states or r.get('tracks') or (r.get('controls') and r['part']['id'] not in ('r452527','r451676')):
            rows.append(row+['state']);continue
        blocked=restricted_faces(r,mats[path])
        if blocked is True:
            rows.append(row+['mask']);continue
        if r.get('hair') or r.get('floor') or not r.get('local'):raise ValueError(path)
        if not path.startswith('Assets/GearBake/Meshes/'+r['source']+'/Local/'):raise ValueError(path)
        assert read(A.parent/path)==r
        for m in allm:assert read(A.parent/m)==g.recipes[m]
        result=solve(r,full=True,restricted=blocked)
        if not result:
            rows.append(row+['no retained contact']);continue
        move,morph,pin,ii,bb,ff,f,u,h,labels=result
        # Reject deteriorations in any pose or overall, including held-out combined poses.
        accept=improves(u,h)
        if accept:blocks[path]=pack(r,result)
        rows.append(row+['pass' if accept else 'reject',move.sum(),morph.sum(),pin.sum(),*u.sum(0),*h.sum(0)])
        with open(cache/(s+'-'+Path(path).stem+'.csv'),'w',newline='') as fcsv:
            out=csv.writer(fcsv);out.writerow('pose old025 old15 oldDepth new025 new15 newDepth'.split())
            for label,old,new in zip(labels,u,h):out.writerow([label,*old,*new])
        print(s,slot,r['part']['id'],'ok' if accept else 'skip',int(u[:,0].sum()),int(h[:,0].sum()),flush=True)
    with open(D/'inventory.csv','w',encoding='utf-8-sig',newline='') as fp:
        out=csv.writer(fp);out.writerow('source slot name path materials status weights figure fabric old025 old15 oldDepth new025 new15 newDepth'.split());out.writerows(rows)
    print(Counter(x[5] for x in rows))
    print(Counter(x[0] for x in rows if x[5]=='pass'))
    with open(D/'fitting.bytes','wb') as out:
        out.write(struct.pack('<ii',1,len(blocks)))
        for path,block in blocks.items():
            key=path.encode('utf8')
            out.write(struct.pack('<ii',len(key),len(block)));out.write(key);out.write(block)
if __name__=='__main__':main()

