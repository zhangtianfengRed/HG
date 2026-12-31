"""Document source lookups separately from assets actually imported into GearLab."""
from pathlib import Path
import json,csv
base=Path(__file__).resolve().parent.parent
out=base/'validation/player'
src=base.parent/'seleka-san/evidence'
items=json.loads((base/'recreation/Recovered/Assets/Resources/SelekaPlayerIndex.json').read_text(encoding='utf-8-sig'))['items']
rows=[]
fields={r['index']:r for r in csv.DictReader((src/'fields.csv').open(encoding='utf-8-sig'))}
def field(idx):
    f=fields[str(idx)]
    return f['owner']+'.'+f['field'].split('>')[0].lstrip('<')+' (#'+str(idx)+')'
def add(cat,id,title,en,language,slot,alias,source):
    rows.append([cat,id,title,en,language,slot,alias,source,'未找到可读原件'])
with (out/'Seleka玩家装备.csv').open(encoding='utf-8-sig') as f:
    for x in csv.DictReader(f):
        cat=x['分类'];n=int(x['配置ID']);key=x['语言键']
        if cat=='通用装备':
            alias='Accessory_'+str(n)
            slot=field(25867)+'['+str(n)+']'
        elif cat=='袜类' and n>100:
            alias='Stocking_'+str(n)
            slot=field(26001)+' + '+field(26002)+'['+str(n-101)+']'
        elif cat=='鞋类' and n in (38,39):
            alias='Shoes_'+str(n)
            slot=field(25999)+'['+str({38:1,39:0}[n])+']'
        else:continue
        assert sum(r['id']==n and r['category']==cat and r['key']==key for r in items)==1
        add(cat,n,x['原文中文'],x['英文'],key,slot,alias,x['原表']+'+'+x['表内偏移'])
assert len(rows)==48
add('外套','','穿戴外套','','',field(25934)+' / '+field(24694),'coatObject','fields.csv')
for name,title,rva in [('Dildo','独立道具','0x319643'),('DroppedCoat','落地外套','0x31976d')]:
    assert name in (src/'player-load-trace.csv').read_text(encoding='utf-8-sig')
    add('放置道具','',title,name,'','models / '+name,name,'player-load-trace.csv '+rva)
assert len(set(r[6] for r in rows))==51
with (out/'Seleka单件核对.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['原类或用途','配置ID','原文中文或用途说明','英文或加载名','语言键','源字段或加载名','接入约定名','证据','本次核对']);w.writerows(rows)
print(len(rows),'lookups, no game assets copied')
