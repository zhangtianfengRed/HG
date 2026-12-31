"""Regenerate project defaults from shipped catalogs. Never touches UserSettings."""
import csv
from pathlib import Path
here=Path(__file__).resolve().parent
import json,re
a=here.parents[1]/"recreation/Recovered/Assets"
d=a/'StreamingAssets'
C={p.parent.name:json.loads(p.read_text(encoding='utf-8-sig')) for p in d.glob('*/catalog.json') if p.parent.name!='HypnoCast'}
C['HypnoWorker']['items']+=json.loads((d/'HypnoWorker/Shop/catalog.json').read_text(encoding='utf-8-sig'))['items']
menu=(a/'Resources/GearActionMenu.prefab').read_text(encoding='utf-8-sig')
import yaml
E=yaml.load('entries:\n  - key: '+menu.split('  - key: ',1)[1],Loader=yaml.CSafeLoader)['entries']

def read(p):return p.read_text(encoding='utf-8-sig')
for folder,label in [('Manaka','本体发型'),('HypnoCast','催眠角色'),('Missions','任务试穿')]:
    C[label]=json.loads(read(a/'Resources/GearStyles'/folder/'catalog.json'))
C['本体发型']['items'].append(dict(key='ManakaHipProp',name='髋部道具',slot='Accessory',group='装备道具'))
local=read(a/'Restored/SourceWardrobeLocal.cs')
slots={}
for line in local.split('static string RoomSlot')[1].split('default:')[0].split(';'):
    if 'case "' in line and 'return "' in line:
        for part in re.findall(r'case "(\d+)"',line):slots[part]=line.split('return "')[-1].split('"')[0]
hidden=set(re.findall(r'\("([^"]+)","([^"]+)"\)',local.split('sharedHiddenMotions=')[1].split('};')[0]))
rules={};report=[]
def add(key,name,group,level=0,side=0,near=None,rate=None,why='日常或证据不足',layer=0,chest=False):
    assert key not in rules,key
    near=(3 if level==2 else 1.4 if level else 0) if near is None else near
    rate=rate or (32 if level==2 else 16)
    r=dict(key=key,level=level,side=side,near=near,rate=rate,layer=layer,chest=chest)
    rules[key]=r
    report.append([key,name,group,['安全','可疑','高危'][level],['任意侧','仅前侧','仅后侧'][side],near,rate if level else 0,why,layer])
def has(pattern,name):return re.search(pattern,name,re.I) is not None
def clothing(source,item):
    name=item['name'];slot=item['slot'];group=item['group']
    if source=='LoveRoom':
        if group in ('套装','状态套装'):slot='Set'
        elif len(item['parts'])==1 and slot=='Accessory':slot=slots.get(item['parts'][0].replace('_alt',''),slot)
    part=name.split(' / ')[-1].split(' · ')[-1]
    layer={'Shirt':1,'Coat':1,'Skirt':2,'Outfit':3,'Swimsuit':3,'Bra':-1,'Underwear':-2}.get(slot,0)
    if slot=='Floor' or group=='掉落物':return {},{}
    if slot in ('Hair','Headband','Glasses','Shoes','Stockings','Gloves'):return {},{}
    if has('髋部道具|口球|dildo|rotor|denma|^vibe$|vibrator|_anus|_vagina|anal plug|nipple.chain',part):
        rear=has('_anus|anal plug',part)
        return dict(level=2,side=2 if rear else 1 if has('nipple|口球',part) else 0,layer=-2 if rear or has('vagina|clitoris',part) else -1 if has('nipple',part) else 0,chest=has('nipple|口球',part),why='特殊装备'),{}
    if has('Expose|Naked|拉带|左拉|右拉|口衔泳衣|SpankTatoo',part):
        rear=has('naked_?ass|butt|skirt.*bottom|shortpants_nakedbottom|hotpants_nakedbottom',part)
        top=has('boob|breast|exposetop|nakedtop',part)
        both=has('exposed$',part)
        return dict(level=2,side=2 if rear else 1 if top else 0,chest=top,layer=-1 if top else -3 if both else -2,why='明确的特殊穿着状态'),{}
    if has('handcuff|chain_hand|chain_.*foot|chestchain|eyemask|束具|nipple|towel_open|jacket_open',name):
        return dict(level=1,near=0,rate=10,why='特殊配件或敞开状态'),{}
    if slot=='Accessory' and has('ribbon|frill|lace|strap|garter',part):return {},{}
    if group=='随身道具' and has('_Mouth|_Head',part):
        return dict(level=1,side=1,near=0,rate=10,chest=True,why='头面部特殊道具'),{}
    if has('panties|panty|内裤|泳裤|underwear_under|_highleg',part):layer=-2
    elif has(r'(^|[ _])bra($|[ _])|胸衣|chestcover|underwear_top',part):layer=-1
    elif slot=='Set' and has('基础内衣|运动内衣|针织内衣|泳装|比基尼|婚纱内衣|bikini|内衣套装',name):layer=-3
    elif source=='Atelier' and slot in ('Set','Shirt','Skirt'):layer={'Set':-3,'Shirt':-1,'Skirt':-2}[slot]
    elif slot in ('Outfit','Swimsuit') and has('bikini|swim|泳装|leotard|泳衣',name):layer=-3
    elif has('比基尼|bikini|泳衣|泳裤',name) and slot in ('Shirt','Skirt'):layer=-layer
    if layer<0:
        return dict(level=1,side=1 if layer==-1 else 0,near=0,rate=8,layer=layer,chest=layer==-1,why='未被外层遮盖的贴身衣物或泳装'),dict(level=2,side=1 if layer==-1 else 0,near=1.8,rate=22,layer=layer,chest=layer==-1,why='脱下贴身衣物')
    if slot in ('Set','Outfit') and has('反兔女郎|拘束装|revealing_sister|DanzaiBandage|GyakuBunny',name):
        return dict(level=1,near=1,rate=12,layer=layer,why='特殊套装'),dict(level=1,why='卸下特殊套装')
    if layer>0:
        return dict(layer=layer),dict(level=1,side=1 if layer==1 else 0,near=0 if slot=='Coat' else 1.2,rate=10,layer=-layer,chest=layer==1,why='移除外层且没有同部位替换')
    return {},{}
for source,c in C.items():
    for item in c['items']:
        for state,rule in zip(('worn','removed'),clothing(source,item)):
            add('/'.join((state,source,item['key'])),item['name'],item['group'],**rule)
names={(n,clip['id']):clip['name'] for n,c in C.items() for clip in c.get('animations',[])+c.get('local',[])}
def motion(e,n):
    cat=e.get('category','')
    if has('Lift(Wide|Tight)Skirt|Skirt · Up$|Up_Skirt|TowelSlideBack|ButtDance|Nice rear view|Oshiri',n):
        return dict(level=1,side=2,why='提裙或后侧动作')
    if has('Shirt[12][LR] · Open|Sailor Up|TowelOpen · Top|ShirtExpose|DressBust_.*UP|Bra(Start|Stop|Idle)|bra · Peel|CoverBreasts|拉开连帽衫|脱衬衫',n):
        high=has('ShirtExpose|Peel|OpenR?[56]|Bra(Start|Idle)',n)
        return dict(level=2 if high else 1,side=1,chest=True,why='上身前侧动作')
    if cat in ('抬臀','背向'):return dict(level=2,side=2,why='后侧互动')
    if cat=='衣物状态':
        if has('Peel_OFF|Corset_OFF|Jacket_OFF',n):return dict(level=1,why='局部解除衣物')
        return {}
    if has('Flash_?(Start|Idle|End)|Peel_OFF|Paizuri|Climax|Ahegao|Pleasure|LyingBJ|MissionaryEX|Sex[ _]|_Egg_|_Toys_|Kiss_Loop',n):
        return dict(level=2,why='明确特殊动作')
    if e.get('intimate'):
        return dict(level=2,why='原动作表特殊标记')
    if cat in ('如厕','淋浴','遮挡与手部') or has('HandCuffs|Shame|CoverCrotch|CupboardHide|TableHide|浴袍|Towel(Open|Slide|_Open)|DressBust|Costume_|Pantaloni|Magliette|Pijama_Pantsuit|Raincoat_Open|Jack_Open|Dressing|Lotion ·|HandBat_Attack|ShyRefusal|Kiss|Towel_Idle',n):
        return dict(level=1,near=0,rate=10,why='需留意的场景或动作')
    if cat=='衣物形变':return dict(level=1,near=0,rate=10,why='局部衣物变化')
    return {}
sets=json.loads(read(d/'GearMotion/ActionSets.json'))['sets']
aliases={(g['source'],alias):p['menu'] for g in sets for p in g['parts']
         for alias in (p['id'],p.get('alias')) if alias and alias!=p['menu']}
menuEntries={(e['source'],e['id']):e for e in E if e['group']==4 and not e.get('expression')}
for e in E:
    if e.get('expression'):continue
    if e['group']==4:
        pair=e['source'],e['id']
        if pair in hidden:continue
        n=names.get(pair,e['title'])
        canonical=(pair[0],aliases.get(pair,pair[1]))
        entry=menuEntries.get(canonical,e)
        preset=motion(entry,names.get(canonical,n))
        if entry!=e:preset['why']='同套共用 '+canonical[1]
        add('motion/'+'/'.join(pair),n,e['category'],**preset)
    else:
        k=e['key'];r={}
        if k in ('coat','sleeve','wear-Shirt','wear-Skirt','wear-Jacket','Jack_Open','Towel_Open','outer'):
            r=dict(level=1,near=0 if k in ('sleeve','wear-Jacket') else 1.4,why='外衣变化')
        if k in ('wear-Bra','wear-Panty'):r=dict(level=2,side=int(k=='wear-Bra'),chest=k=='wear-Bra',why='贴身穿脱')
        add('action/'+k,e['title'],'快捷动作',**r)
add('action/drop','放下外套','原版动作',2,why='原版放下外套')
assert all(rules['motion/Roxanne/sharedassets1.assets:'+i]['side']==2 for i in ['2999','3000','2946','2947'])
assert rules['motion/NTRMaster/shape_r19044_1']['side']==2
assert not any(k.startswith(('worn/','removed/')) and rules[k]['level'] for k in rules if k.startswith(('worn/本体发型/','removed/本体发型/')) and not k.endswith('ManakaHipProp'))
for (src,alias),target in aliases.items():
    akey='motion/'+src+'/'+alias
    tkey='motion/'+src+'/'+target
    if akey in rules and tkey in rules:
        assert all(rules[akey][f]==rules[tkey][f] for f in ['level','side','rate','near','chest'])
for r in rules.values():
    assert r['side'] in range(3) and r['level'] in range(3) and 0<=r['near']<=8 and 0<r['rate']<=100
output=a/'Resources/GearResidentDefaults.json'
output.write_text('{"rules":[\n'+',\n'.join(json.dumps(r,ensure_ascii=False,separators=(',',':')) for r in rules.values())+'\n]}\n',encoding='utf8',newline='\n')
assert json.loads(read(output))['rules']==list(rules.values())
with (here/'risk.csv').open('w',encoding='utf-8-sig',newline='') as f:
    out=csv.writer(f)
    out.writerow(['规则键','名称','分组','风险','玩家可见侧','暴露距离（米）','增长基值','依据','遮盖层'])
    out.writerows(report)
for scope in ('worn','removed','motion','action'):
    rows=[r for r in rules.values() if r['key'].startswith(scope+'/')]
    print(scope,len(rows),[sum(r['level']==k for r in rows) for k in range(3)])
print(len(report),'unique rules; safe / suspicious / high. Not a Unity playback test.')

