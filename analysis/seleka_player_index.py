"""Build the GearLab reference catalog; do not infer links from text or slot numbers."""
from pathlib import Path
import csv,json,hashlib
def read(n):
    with Path('validation/player',n+'.csv').open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
items=[]
for r in read('Seleka玩家装备'):
    items.append(dict(category=r['分类'],id=int(r['配置ID']),label=r['原文中文'],name=r['英文'],key=r['语言键'],source=r['原表']+'+'+r['表内偏移']))
for r in read('Seleka动作'):
    items.append(dict(category='动作',id=int(r['动作ID']),label=r['名称'],name='',key=r['语言键'],source=r['原表']+'+'+r['表内偏移']))
assert len(items)==75 and len({(x['category'],x['id']) for x in items})==75
source=Path('../seleka-san/input')
asset=next(source.glob('*_Data/StreamingAssets/StandaloneWindows64/-265379604'))
assert hashlib.sha256(asset.read_bytes()).hexdigest()=='ebee919f4365b4505c8faa918f1bf15fc61f36997af09ca7f6eb14fc33929c4a'
with asset.open('rb') as f:direct=f.read(8)==b'UnityFS\0'
out=Path('validation/BindProbe/Assets/Resources/SelekaPlayerIndex.json')
import shutil
from PIL import Image
evidence=Path('../seleka-san/evidence')
def data(n):return json.loads((evidence/n).read_text(encoding='utf-8-sig'))
actions={x['ActionType']:x for x in data('player-input.json')['actions']}
ward={(x['category'],int(x['id'])):x for x in csv.DictReader((evidence/'wardrobe.csv').open(encoding='utf-8-sig'))}
src=Path('extracted/SelekaStatic/ExportedProject/Assets/Texture2D')
dest=out.parent/'SelekaRing'
dest.mkdir(exist_ok=True)
origins=[]
for row in items:
    key=row['category'],row['id']
    if row['category']!='动作':
        item=ward[key]
        assert item['key']==row['key'] and row['source']==item['source']+'+'+item['objectOffset']
        row.update(price=int(float(item['price'] or 0)),effect=item['effect'],jp=item['ja'],ring=-1)
        continue
    a=actions[row['id']]
    assert row['source']==a['source']+'+'+str(a['objectOffset'])
    row.update(kind=a['kind'],action=a['enum'],rank=a['ReleaseRank'],ring=a.get('ring',-1),
               x=a.get('x',0),y=a.get('y',0),direct=' / '.join(a['direct']))
    if row['ring']<0:continue
    name='Ring'+str(row['ring'])+'.png'
    p=src/name;q=dest/name
    with Image.open(p) as img:
        assert img.size==(700,700) and img.mode=='RGBA'
        assert img.getpixel((round(350+row['x']),round(350-row['y'])))[3]>0
    shutil.copyfile(p,q)
    origins.append([row['ring'],a['sprite'],a['texture'],str(p),name,hashlib.sha256(p.read_bytes()).hexdigest()])
assert len(origins)==8
with Path('validation/player/Seleka轮盘来源.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f)
    writer.writerow(['序号','sharedassets2.assets SpriteID','源贴图','导出路径','文件名','SHA256'])
    writer.writerows(sorted(origins))
out.write_text(json.dumps({'items':items},ensure_ascii=False,indent=1),encoding='utf8')
print('configuration',len(items),'file',asset.name,'UnityFS',direct)

