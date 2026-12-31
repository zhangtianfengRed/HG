from pathlib import Path
import csv,sys,struct,json,re
project=Path('../seleka-san')
sys.path.insert(0,str(project/'analysis'))
from bundle import Bundle
def rows(file):
    with (project/'evidence'/file).open(encoding='utf-8-sig') as f: yield from csv.DictReader(f)
b=Bundle(project/'input')
obs={x['member']+'#'+x['pathID']:x for x in rows('assets.csv')}
result=[]
for x in rows('behaviours.csv'):
    if x['class'] not in ('DildoManager','InGameAssetReferencer'):continue
    file=x['member']
    f=b.load(file)
    raw=f.objects[int(x['pathID'])].get_raw_data()
    assert len(raw)==44
    i,j=struct.unpack_from('<iq',raw,32)
    key=(f.externals[i-1].path if i else file)+'#'+str(j)
    print(file,i,j, str(obs.get(key))[:280])
    result.append(dict(component=x['class'],id=file+'#'+x['pathID'],length=len(raw),offset32=raw[32:].hex(),reference=key,asset=obs.get(key)))
    del f
Path('validation/seleka-item-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')


metadata=next((project/'input').glob('*_Data/il2cpp_data/Metadata/global-metadata.dat')).read_bytes()
offset,size,origin,length=struct.unpack_from('<4I',metadata,8)
literals={}
for i in range(0,size,8):
    n,pos=struct.unpack_from('<II',metadata,offset+i)
    if n>64:continue
    label=metadata[origin+pos:origin+pos+n].decode(errors='replace')
    if label in ('IngameSelestia','OutgameSelestia','DroppedCoat','Dildo'):
        literals[label]=dict(index=i//8,offset=origin+pos,exactNameMatches=[k for k,o in obs.items() if o['name'].lower()==label.lower()])
counts={c:0 for c in ('PlayerController','OutGameCharacterController','PlayerAccessoryController','PlayerShoesController','PlayerStockingController','DildoController','NipplesAccessoryController','HairController','CharacterMaterialController')}
for row in rows('behaviours.csv'):
    if row['class'] in counts:counts[row['class']]+=1
print(literals,counts)
Path('validation/player/Seleka引用.json').write_text(json.dumps(dict(literals=literals,components=counts,sceneReferences=result),ensure_ascii=False,indent=2),encoding='utf-8')
