from pathlib import Path
import csv,re,json
from collections import defaultdict
root=Path('recreation/Recovered/Assets')
paths={}
for f in root.rglob('*.meta'):
    g=re.search(rb'^guid: (\w+)',f.read_bytes(),re.M)
    if g and f.with_suffix('').is_file():paths[g[1]]=f.with_suffix('')
refs=defaultdict(list)
for g,f in paths.items():
    if f.suffix not in ('.unity','.prefab','.asset','.mat','.controller','.anim'):continue
    for target in set(re.findall(rb'guid: ([a-f0-9]{32})',f.read_bytes())):
        refs[target].append(f.name)
keys={'Konbini':'konbini|conbini|convenience|conbenience','MyPark':'(?<![a-z])park(?!ing)|missionpark|mypark','StationFront':'stationfront|station_front','Mall':'shoppingmall|mansionmall|^mall','Fashion_shop':'fashion','Mansion':'mansion(?!mall)'}
out={}
for k,pattern in keys.items():
    items={f.relative_to(root).as_posix():refs[g] for g,f in paths.items() if re.search(pattern,f.stem,re.I)}
    missions=[n for n in items if n.startswith('MonoBehaviour/Mission')]
    art={n:v for n,v in items.items() if not n.startswith('MonoBehaviour/')}
    print(k,len(missions),sum('MMission.asset' in items[n] for n in missions),len(art))
    for n,v in art.items():print(n,v[:4])
    out[k]=items
out['navigation']={f.name:refs[g] for g,f in paths.items() if f.parent.name=='NavMeshData'}
print(out['navigation'])
Path('evidence/stage-resources.json').write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding='utf8')


