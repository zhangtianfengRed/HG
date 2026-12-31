"""Verify final menu binary, controller lookup and first-choice state coverage."""
import csv,json,math,re,struct,collections
from pathlib import Path
here=Path(__file__).resolve().parent
a=here.parents[1]/'recreation/Recovered/Assets'
g=a/'StreamingAssets/GearMotion'
def txt(path):return path.read_text(encoding='utf-8-sig')
def read(path):return json.loads(txt(path))
def cs(name):return txt(a/'Restored'/(name+'.cs'))
data=read(g/'FaceRoutes.json')
binary=(g/'MenuFaces.bytes').read_bytes()
shapes=set(re.findall(r'    - name: (.*)',txt(a/'zzz-externalencryptasset/trial/selestia/Body.001.asset')))
menu={}
for block in txt(a/'Resources/GearActionMenu.prefab').split('  - key: ')[1:]:
    fields=dict(re.findall(r'^    (source|id|title|suggestion|expression|faceAt|group|duration): (.*)$',block,re.M))
    if fields.get('group')!='4':continue
    v={k:json.loads(s) for k,s in fields.items()}
    menu[v['source'],v['id']]=v
def inspect(pos):
    def take():
        nonlocal pos
        n=struct.unpack_from('<i',binary,pos)[0];pos+=4
        assert n>0
        return n
    names=set()
    for _ in range(take()):
        n=take();name=binary[pos:pos+n].decode();pos+=n
        count=take();assert pos+count*4<=len(binary)
        assert name not in names
        names.add(name)
        assert all(math.isfinite(x[0]) for x in struct.iter_unpack('<f',binary[pos:pos+4*count]))
        pos+=4*count
    assert names&shapes,names
    return len(names&shapes)
offsets={m['faceAt'] for m in menu.values() if m['faceAt']>=0}
for offset in offsets:inspect(offset)
print(len(offsets),'unique nonempty offsets checked against',len(shapes),'Manaka channels')
assert sum(m['faceAt']>=0 and not m['expression'] for m in menu.values())==282
assert menu['LoveRoom','preset-0']['faceAt']==-1
def face(key):
    m=menu[key]
    assert m['expression'] and m['faceAt']>=0,key
pools={p['group']:p['tracks'] for p in data['pools']}
assert {k:len(v) for k,v in pools.items()}=={1:4,2:58}
for group,tracks in pools.items():
    for i in tracks:face(('LoveRoom',i))
face(('Roxanne','sharedassets1.assets:2812'))
clips=read(a/'Resources/MissionsPlus/Clips.json')['clips']
slots={c['id']:c['slot'] for c in clips}
rules={(r['source'],r['state']):r for r in data['routes']}
assert len(rules)==len(data['routes'])
allcounts=collections.Counter()
allrows=[]
for src in ('HypnoWorker','Roxanne','LoveHotel','NTRMaster','LoveRoom','Missions'):
    ss=read(g/(src+'.json'))['states']
    preferred={}
    for i,x in enumerate(ss):
        if x['id'] not in preferred or ss[preferred[x['id']]].get('mirror') and not x.get('mirror'):preferred[x['id']]=i
    chosen=set()
    for s in read(g/'ActionSets.json')['sets']:
        if s['source']!=src:continue
        for p in s['parts']:
            if p['state']>=0 and p['id'] not in chosen:
                preferred[p['id']]=p['state'];chosen.add(p['id'])
    counts=collections.Counter()
    for j,x in enumerate(ss):
        i=x['id'];key=slots.get(i,x['clip']) if src=='Missions' else i
        entry=menu.get((src,key))
        rule=rules.get((src,j))
        if rule:
            assert rule['id']==i and entry and entry['faceAt']<0,(src,i)
            if rule['track']:face((rule['origin'],rule['track']))
            if rule.get('partner'):face((rule['origin'],rule['partner']))
            if rule['pool']:assert rule['pool'] in pools and src=='LoveRoom'
            kind={'Roxanne':'眨眼与呼吸','NTRMaster':'控制器条件','LoveRoom':'同组轮换','LoveHotel':'表情层待机','HypnoWorker':'情绪适配','Missions':'阶段适配'}[src]
            if rule.get('phase'):kind='阶段建议'
        elif entry and entry['faceAt']>=0:kind='自带曲线'
        elif entry and (entry['suggestion'] or re.search('睡眠|大笑|惊讶|吓了|害羞|哭泣|挥手|致意|聊天',entry['title'])):kind='预览建议'
        else:kind='角色默认'
        if preferred[i]==j:
            counts[kind]+=1
            allrows.append([src,i,x['name'],j,kind,rule['track'] if rule else '',rule['pool'] if rule else 0])
    print(src,dict(counts));allcounts.update(counts)
assert len(allrows)==1768 and allcounts['自带曲线']==282
assert sum(bool(r.get('partner')) for r in rules.values())==50
assert sum(bool(r.get('phase')) for r in rules.values())==150
assert [r['track'].split(':')[-1] for r in data['routes'] if r['source']=='NTRMaster' and r['state'] in range(54,59)]==['691','689','686','685','690']
with (here/'face-coverage.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow('来源 动作ID 首选状态 状态表索引 类型 表情ID 同组池'.split());w.writerows(allrows)
lab=cs('GearLab');facial=cs('GearLabFaces');motion=cs('GearMotion')
assert lab.index('RestoreFaceLayer();')<lab.index('missions.Advance(')
assert lab.index('Wardrobe.Follow(')<lab.index('UpdateHint();')
assert facial.index('ApplyRoutedFace();')<facial.index('selectedFace.Apply(')
assert 'if(paused)return;' in motion and motion.index('if(paused)return;')<motion.index('FacialTime+=step;')
assert 'FacialTime=elapsed*Span;' in motion and 'FacialTime=phase*Span;' in motion and 'rule.id==id' in facial
assert 'if(native && missions.HasMotionState)return;' in facial
print('First-choice state audit:',dict(allcounts))
print('Static checks only. No Unity execution, compilation or visual acceptance.')
