"""Read player-facing item and action data only, preserving source IDs and conditional unlocks."""
from pathlib import Path
import csv,struct,json,os,sys,re
root=Path(__file__).resolve().parents[1]
sel=root.parent/'seleka-san/evidence'
sm=root.parent/'secret-missions'
out=root/'validation/player'
out.mkdir(exist_ok=True)
def table(path):
    with path.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def write(path,cols,rows):
    with (out/path).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(cols.split());w.writerows(rows)
gm=json.loads((sel/'gameplay.json').read_text(encoding='utf8'))
ranks={r['Rank']:r['NeedPoint'] for r in gm['ranks']}
write('Seleka动作.csv','动作ID 名称 语言键 开放等级 对应NeedPoint 原表 表内偏移',
      [[r['ActionType'],r['zh'],r['Name'],r['ReleaseRank'],ranks[r['ReleaseRank']],r['source'],r['objectOffset']] for r in gm['actions']])
ward=table(sel/'wardrobe.csv')
write('Seleka玩家装备.csv','分类 配置ID 原文中文 英文 价格 特效ID 语言键 原表 表内偏移 玩家模型',
      [[r[k] for k in ('category','id','zh','en','price','effectId','key','source','objectOffset')]+['尚未定位'] for r in ward])
os.chdir(sm)
sys.path.insert(0,str(sm/'tools'))
from data import Bin,st,script,raw,clothing,g,s
def seq(fn,b):
    n=b.u();assert n<100
    return [fn() for i in range(n)]
def unlocks(b):
    slots=seq(b.u,b)
    ids=seq(b.text,b)
    return slots,ids
missions=[]
mapping={}
for k in st:
    if script(k)!='MissionDefinitionAsset':continue
    b=Bin(k,28)
    name=b.text()
    version,id,source=b.u(),b.text(),b.u()
    if source!=1:continue
    title,desc,author=b.text(),b.text(),b.text()
    free=b.u()
    day,loc,scene,nxt=[b.text() for i in range(4)]
    score,bed=b.u(),b.u()
    reset,startHooks,endHooks=seq(b.u,b),seq(b.text,b),seq(b.text,b)
    offset=b.i
    slots,flags=unlocks(b)
    missions.append([k,id,title,'开始',offset,'',','.join(map(str,slots)),','.join(flags)])
    count=b.u();assert count<50
    for j in range(count):
        offset=b.i
        display,icon=b.text(),b.ptr()
        slots,flags=unlocks(b)
        missions.append([k,id,title,'完成奖励',offset,display,','.join(map(str,slots)),','.join(flags)])
        for flag in flags:mapping.setdefault(flag,[]).append((id,title,display))
assert len({x[1] for x in missions})==8
write('Missions任务.csv','资源ID 任务ID 任务 阶段 偏移 奖励名称 开放脱卸槽位 解锁键',missions)
actions=table(sm/'analysis/情境动作配置.csv')
rows=[]
usage={}
for k in s:
    if script(k) not in ('ActionManager','ChairInteractionController','BedInteractionController','Toy'):continue
    for i in range(32,len(bytes.fromhex(raw[k]))-11,4):
        try: ref=Bin(k,i).ptr()
        except (AssertionError,IndexError):continue
        if ref and script(ref)=='ActionData':
            usage.setdefault(ref,[]).append(f'{script(k)} [{k}+{i}]')
toy=Bin('level2:13516').ptr()
assert g[toy][0]=='Dildo_SpawnProp' and 'sharedassets2.assets:1522' in g[toy][2]
assert len(usage)==9
for a in actions:
    flag='action.'+a['标识']
    reward=mapping.get(flag)
    rows.append([a['配置ID'],a['标识'],a['动作资源'],a['字段一'],a['字段二'],' | '.join(' / '.join(x) for x in reward) if reward else '未在完成奖励中匹配',' | '.join(usage[a['配置ID']])])
write('Missions情境动作.csv','资源ID 动作ID 动作资源 循环触发 结束触发 完成奖励来源 玩家引用',rows)
buf=bytes.fromhex(raw['level2:13380'])
end=buf.index(b"Can'tt do this right now.")-4
size=struct.unpack_from('<5i',buf,end-20)
assert size==(4,1,2,3,4)
items=list(clothing())
assert len(items)==65
write('Missions玩家衣柜.csv','名称 ID 初始穿着 占用槽位 涉及进度锁定槽位 穿戴对象 掉落对象 折叠或手持对象 配置偏移',
      [[x[2],x[1],x[8],str(x[7]),str(sorted(set(x[7])&set(size[1:]))),x[3],x[4],x[5],x[0]] for x in items])
print(len(ward),len(gm['actions']),len(items),len(missions),len(rows))
for a in missions:
    if a[6] or 'action.' in a[7]:print(a[1],a[3],a[5:])


