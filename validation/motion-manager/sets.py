"""Derive preview sets from player state bindings and explicit pose references."""
import json,re,csv,collections
from pathlib import Path
here=Path(__file__).resolve().parent
root=here.parents[1]
assets=root/'recreation/Recovered/Assets'
stream=assets/'StreamingAssets'
out=stream/'GearMotion'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
menu=(assets/'Resources/GearActionMenu.prefab').read_text(encoding='utf8')
titles={(s,i):t for t,s,i in re.findall(r'title: "([^"]*)"\s+group: 4\s+source: "(.*?)"\s+id: "(.*?)"',menu)}
sets=[]
audit=[]
names={
    'Free Locomotion':'自由移动','Free Locomotion 0':'自由移动 2','Swimming':'游泳','Free Crouch':'俯卧移动',
    'Locomotion Emb Set 2':'局促移动','Toy Mov':'道具移动','ToyCrouch':'道具蹲行','Strafing Movement':'侧移',
    'SCR Gunpoint Hands Up':'举手','SCR Hands On Head Walking':'抱头行走','SCR Crying Over Body Stand Kneel':'跪下哭泣',
    'SCR Kneeling With Handcuffs':'戴手铐跪下','Big Shame':'害羞','KA Sit':'坐下环顾','SitStool':'坐凳',
    'Jack':'外套开合','Towel':'浴巾开合','Magliette':'上衣开合','Raincoat':'雨衣开合','Costume Top':'泳装上身',
    'Costume Bot':'泳装下身','DressBust Bot':'裙装下摆','DressBust UP':'裙装上身','Pijama Pantsuit Top':'睡衣上身',
    'Pijama Pantsuit':'连体睡衣','LiftWideSkirt':'宽裙提放','LiftTightSkirt':'窄裙提放','Bra':'内衣开合',
    'PoliceUniformShirtExpose':'制服衬衣','Pantaloni':'裤装','Underwear':'内裤','Apron':'围裙','Bunny':'兔女郎装',
    'BoxHold Flash':'抱箱互动','BoxScrap Flash':'纸箱互动','A00 BoxSide Flash':'侧抱箱互动',
    'A01 FloatRing Flash':'泳圈互动','A01 FlutterBoard Flash':'浮板互动','Crawl Pee':'爬姿如厕',
    'Kouhaii lifthip':'抬臀','Kouhaii desk':'桌边','Kouhaii wall':'墙边','Kijyoui bed':'床上',
    'Haimenzai sofa':'沙发','Seijyoui spooning':'侧卧','Ekiben back':'背向','Shy':'害羞训练','Kiss':'亲吻',
    'Paizuri mount':'亲密互动 1','Fellatio nohand':'亲密互动 2','Lifthip':'抬臀训练',
    'KA Idle01 breathing':'呼吸待机','KA Walk04':'步行','KA TurnLeft 90':'左转','Crawling':'爬行',
    'Armature|FloorHandjob':'FloorHandjob','P1 Mirror':'P1 镜像','H2 · CharacterCowgirlH2':'H2','H2 · CharacterCowgirlFace':'H2 Face',
    'pee':'如厕','Uri 1':'站姿如厕','Uri 2':'蹲姿如厕 2','Uri Crouch':'俯身如厕','Squat Pee':'蹲姿如厕 1',
    'Chair Pee':'坐姿如厕','Chair Masturbation':'椅上互动','ChairRub':'椅边互动','Chair Dildo':'椅上道具',
    'Wall Dildo':'墙面道具','Dildo':'坐姿道具 1','NewDildo':'坐姿道具 2','Standing Masturb':'站姿互动',
    'Lay Down Masturbate':'躺姿互动','CrawlingBlendTree':'蹲伏移动','StandardBlendTree 0':'标准移动',
    'First Person':'第一人称移动','Idle Walk Run Blend':'待机与走跑','Dressing Blend Tree':'换装待机',
    'Breast Cover Blend Tree':'手臂遮挡'
}
def add(title,parts):
    if len(parts)<2:return
    for p in parts:
        assert (src,p['menu']) in titles,(src,p)
    sets.append(dict(source=src,title=names.get(title,title),parts=parts))
def part(i,label,speed=False,alias=''):
    return dict(state=states.index(byid[i]),id=i,menu=slots.get(i,i),label=label,speed=speed,alias=alias)
for src in ('HypnoWorker','Roxanne','LoveHotel','NTRMaster','LoveRoom','Missions'):
    states=read(out/(src+'.json'))['states']
    byid={}
    for x in states:
        byid.setdefault(x['id'],x)
    if src=='Missions':
        layered={'Stand To Sit','Chair Pee End','ChairRubFinished','ChairRubFinishFrame',
                 'ChairRubSitDown','ChairEdgeLoop','Coat Toggle','Coat Toggle Reverse',
                 'Pull Hoodie','Hold Hoodie','Close Hoodie','Breast Cover Blend Tree',
                 'Idle Walk Run Blend','CrawlingBlendTree','Dressing Blend Tree','Shy Blend Tree',
                 'StandardBlendTree 0','First Person'}
        for x in states:
            if x['name']=='First Person' and byid[x['id']]['name']=='StandardBlendTree 0':continue
            if (x['name'].startswith('Uri_') or (x['name'] in layered and x['layer']>0)
                or (x['layer'] in (12,14,15,16,26,27) and x['rate']>0 and x['name']!='Idle Frame')):
                byid[x['id']]=x
    slots={}
    groups=collections.defaultdict(dict)
    if src=='LoveRoom':
        clips={x['id']:x for x in read(stream/src/'catalog.json')['animations']}
        with (root.parent/'love-room/evidence/poses.csv').open(encoding='utf-8-sig') as f:
            for r in csv.DictReader(f):
                i=r['id']
                if not i.startswith('pose-'):continue
                groups[byid[i]['group']][i]=r
        for key,rows in groups.items():
            if len(rows)==1:continue
            parts=[]
            for kind in ['action','slowAction','fastAction']:
                i=key+'-'+kind
                c=clips[i]
                raw=next(k for k,v in clips.items() if not k.startswith('pose-') and v.get('path')==c['path'] and v.get('file')==c['file'])
                assert byid[raw]['clip'].endswith('_'+dict(action='medium',slowAction='slow',fastAction='fast')[kind]+'_female')
                assert abs(c['duration']-c['finish'])<.001 and c['begin']==0 and abs(clips[raw]['duration']-c['duration'])<.001
                assert byid[raw]['origin']==rows[i]['definition'] and raw==rows[i]['clip']
                parts.append(part(i,byid[i]['name'],True,raw))
            add(byid[i]['clip'],parts)
        assert sum(len(v)==3 for v in groups.values())==104
    else:
        if src=='Missions':
            slots={x['id']:x['slot'] for x in read(assets/'Resources/MissionsPlus/Clips.json')['clips']}
            for i,x in byid.items():
                if (src,x['clip']) in titles:slots.setdefault(i,x['clip'])
        for i,x in byid.items():
            c,n=x['clip'],x['name']
            if (src,slots.get(i,i)) not in titles:continue
            key=''
            if src=='HypnoWorker':
                key=x['group']
                if 'Massage' in n:key+=' 按摩'
            if src=='LoveHotel':
                m=re.fullmatch(r'(Milltina_.*)_\d+[BD]?(?:_[LR]|_kousoku)?',n)
                if m:key=m[1]
                elif n.startswith(('Shy_','Kiss_','Lifthip','Paizuri','Manko','Waki','KA_Sit_Sorrow_')):key='坐姿情绪' if n.startswith('KA_') else n.split('_')[0]
            if src=='NTRMaster':
                m=re.match(r'(.+?)_\d\d(?:_|Idle|Loop|Climax|Intsert|Slow|Medium|Fast|$)',c)
                if m:key=m[1]+(' Mirror' if c.endswith('_Mirror') else '')
                if c.startswith('KA_Crawling_Baby_'):key='Crawling'
                if c.startswith('Shinano_UncleSex'):key='UncleSex'
                if n in ('KA_Idle01_breathing','KA_Walk04','KA_TurnLeft_90'):key=n
            if src=='Roxanne':
                m=re.fullmatch(r'(.+?)(?:_)?(?:Start|Idle|End|Loop|Stop|Enter|Exit|Open|Close|Go_Idle|Fine_Idle|StartToIdle|EndIdle)(_(?:Top|Bot|UP))?',c)
                if m:key=m[1]+(m[2] or '')
                if c.startswith('Costume_Bot_'):key='Costume_Bot'
                if re.match(r'\d+_PoliceUniformShirtExpose_',c):key='PoliceUniformShirtExpose'
                if c=='Stop_Vamp':key='Vamp'
                if c.startswith('KA_Sit_'):key='KA_Sit'
                if c=='Underwear_idle':key='Underwear'
                if c.startswith('Pantaloni'):key='Pantaloni'
                if c.startswith('Pijama_Pantsuit_') and '_Top_' not in c:key='Pijama_Pantsuit'
                if c.startswith('Underwear_'):key='Underwear'
                if c.startswith('Crawl_FWD'):key='匍匐前进'
                if 'FloorDidlo_' in c or 'WallDildo_BendOver' in c:key=c[3:].removesuffix('_ORG')
                pose=re.fullmatch(r'(?:Pose|Orgasm)_?(\d+)(?:Start|Loop)?',c)
                if pose:key='姿势 '+pose[1]
                for token,title in [('Dumpster','垃圾箱藏身'),('CupboardHide','柜内藏身'),
                                    ('TableHideB','桌下藏身'),('HideProne','俯卧藏身'),('Ladder','梯子')]:
                    if token in c:key=title
                if n in ('Free Locomotion','Free Crouch','Swimming','ToyCrouch','Toy Mov',
                         'Strafing Movement','Locomotion_Emb_Set_2','Free Locomotion 0'):key=n
                if c.startswith('Swimming_Under_'):key='潜水'
                if c.startswith('Pick_'):key='拾取高度'
            if src=='Missions':
                for pattern in ('Chair Masturbation','Chair Pee','Dog Pee','Squat Pee','StandPee','pee ','Uri_1_','Uri_2_','Uri_Crouch_','NewDildo','Dildo ','Chair Dildo','Wall Dildo','Lay Down Masturbate','ChairRub','Masturbate','ClitRub','Hold Phone Landscape','Standing Masturb'):
                    if c.startswith(pattern):key=pattern.strip();break
                if n.startswith('Uri_'):key=n.rsplit('_',1)[0]
                if n.startswith('♀-ShowerAnim_') or n=='Shower Idle':key='淋浴'
                if c in ('Stand To Sit','Casual Sit','Sit To Stand'):key='坐下与起身'
                if c in ('Hold Phone','Hold Phone Loop'):key='手机'
                if c in ('Phone in-out','Phone holding'):key='取放手机'
                if c in ('JumpStart','InAir','JumpLand','Walk_N_Land','Run_N_Land'):key='跳跃与落地'
                if c.startswith('Breast Cupping '):key='胸部适配'
                if c.startswith('Shy '):key='害羞移动'
                if c in ('ChairRubSitDown','ChairEdgeLoop'):key='ChairRub'
                if c.startswith('WallDildo'):key='Wall Dildo'
                if c.startswith('Toy Masturbation'):key='道具互动'
                if n.startswith('Lay Sleep') or n in ('Stand To Lay','Lay Down Idle','Lay Down Idle End'):key='躺下与睡眠'
                if n.startswith('Coat Toggle'):key='浴袍开合'
                if n in ('Pull Hoodie','Hold Hoodie','Close Hoodie'):key='帽衫开合'
                if c in ('Clothes Hold','Small Clothes Hold'):key='手持衣物'
                if n in ('Idle Walk Run Blend','CrawlingBlendTree','Dressing Blend Tree','StandardBlendTree 0',
                         'First Person','Breast Cover Blend Tree'):key=n
                if c.lower().startswith('washer'):key='洗衣机'
            layer=x['layer']
            if src=='HypnoWorker' and 'Massage' in n:layer=0
            if src=='Missions' and key in ('害羞移动','ChairRub','淋浴','道具互动','洗衣机'):layer=-1
            if key:groups[x['origin'],layer,key][i]=x
        for (_,layer,key),rows in groups.items():
            if len(rows)<2:continue
            def order(x):
                c=x['clip']
                if src=='HypnoWorker':return -1 if 'Standby' in x['name'] else x['index']
                if c.startswith('pee start') or c=='Shy Idle':return 0
                if c=='InAir':return 1
                if c in ('Kiss_Idle','Dressing Idle Long'):return -1
                if c=='Lay Down Idle Begin' or c=='Pull Hoodie':return -1
                if c=='Lay Down Idle':return 0
                if c=='Lay Down Sleep To Stand' or c.startswith('Orgasm'):return 9
                if c.endswith('FinishFrame'):return 10
                if c.startswith('MCU_am_Stand_Dumpster_Open'):return -1
                if c=='Shy Jog':return 6
                if src=='LoveHotel':c=x['name']
                if c.startswith('♀-ShowerAnim_'):return int(c.split('_')[-1])
                if c=='Shower Idle':return 0
                if c in ('Stand To Sit','Chair Dildo Place-Take','Dildo Sit','NewDildoSit','WallDildoPlace','Dildo Place'):return 0
                if c in ('Sit To Stand','Dildo Take','WallDildoTake') or c.endswith('_ORG'):return 10
                if 'Fast' in c and src!='NTRMaster':return 5
                if 'Loop' in c and src!='NTRMaster':return 4
                m=re.search(r'_(\d\d)(?!\d)',x['name'])
                if m and src in ('LoveHotel','NTRMaster'):return int(m[1])
                if re.search('Start|Begin|Enter|Entry|Open|Standby|SitDown',c):return 0
                if re.search('Finish|End|Stop|Exit|Close|Climax',c):return 8
                return 4
            parts=[]
            for x in sorted(rows.values(),key=order):
                i=x['id']
                label=titles[src,slots.get(i,i)]
                if src=='HypnoWorker' and not key.startswith('P'):
                    suffix=x['name'].split('_',1)[1] if key.startswith('P') else x['name'][len(key):].strip('_')
                    label=dict(Standby='准备',Insert='进入',Finish='结束',After='收尾',Loop='循环',End='收尾').get(suffix,suffix or '开场')
                    if suffix=='Piston':label=['弱','强'][sum(p['speed'] for p in parts)]
                speed=x['name']=='ChairMasturbation' or key=='匍匐前进' or bool(re.search(r'(Slow|Fast|Medium|Normal|Loop)(?:_Mirror)?$',x['clip']))
                if src=='NTRMaster':
                    for suffix,desc in [('Slow','慢速'),('Normal','常速'),('Medium','中速'),('Fast','快速'),('Climax','结束'),('Idle','待机'),('Loop','循环'),('Insert','进入'),('Intsert','进入')]:
                        if x['clip'].removesuffix('_Mirror').endswith(suffix):label=desc;break
                    if x['clip'].endswith('SexIdle'):label='结束待机'
                if x['name']=='Kiss_Idle':label='待机'
                if x['name']=='ChairMasturbation':label='快速' if 'Fast' in x['clip'] else '常速'
                if 'Massage' in x['name'] and src=='HypnoWorker':
                    label=dict(MassageStandby='准备',MassageToes='脚趾',MassageShrug='耸肩',MassageHips='髋部',MassageTwitch='颤动')[x['name'].split('_')[1]]
                if key=='淋浴':label=x['name'].replace('♀-ShowerAnim_','阶段 ').replace('Shower Idle','待机')
                if key=='匍匐前进':label='快速' if 'FAST' in x['clip'] else '常速'
                parts.append(part(i,label,speed))
            title=key.replace('Milltina_','').replace('Armature_','').replace('Shinano_','').replace('_',' ')
            if key.startswith('G_talk'):title={'G_talk-normal':'普通交谈','G_talk-explain':'解释','G_talk-shy':'害羞交谈'}[key]
            if key=='Shinano_H2':title+=' · '+x['controller']
            if key.startswith('姿势 '):
                assert all(any(states[e['to']]['id']==b['id'] for e in byid[a['id']]['edges']) for a,b in zip(parts,parts[1:]))
            if src=='HypnoWorker' and key.startswith('P') and '按摩' not in key:
                # Stage reuses the P4 leaves in P13 and standby as After in several other sets.
                parts=[]
                for at,b in enumerate(states):
                    if b['group']!=key or 'Massage' in b['name']:continue
                    kind=b['name'].split('_')[1]
                    label=dict(Standby='准备',Insert='进入',Finish='结束',After='收尾').get(kind)
                    if kind=='Piston':label=['弱','强'][sum(p['speed'] for p in parts)]
                    parts.append(dict(part(b['id'],label,kind=='Piston'),state=at))
                assert len(parts)==6
            add(title,parts)
    selected=[s for s in sets if s['source']==src]
    ids=[i for s in selected for p in s['parts'] for i in (p['id'],p['alias']) if i]
    assert (src=='HypnoWorker' or len(ids)==len(set(ids))) and set(ids)<=byid.keys()
    print(src,len(byid),len(set(ids)),'->',len(selected))
    for i,x in byid.items():
        found=[(s['title'],p['label']) for s in selected for p in s['parts'] if i in (p['id'],p['alias'])]
        reason='原配置同片段同区间' if any(p['alias']==i for s in selected for p in s['parts']) else '套内' if found else '独立时间区间' if i.startswith('pose-') else '保留独立定义' if src=='LoveRoom' else '无已确认的同套映射'
        audit.append([src,i,x['clip'],x['origin'],x['layer'],x['name'],reason,' / '.join(t+' · '+l for t,l in found)])
assert len(audit)==1768
src='NTRMaster'
bat={x['name']:x for x in read(stream/src/'catalog.json')['local'] if x.get('part')=='n4798' and not x.get('hidden')}
parts=[]
for name,label in zip(('Equip','Idle','Walk','Run','Attack4','Attack6'),('装备','待机','行走','跑步','挥击','连击')):
    i=bat['HandBat_'+name]['id']
    parts.append(dict(id=i,menu=i,label=label,state=-1,speed=False,alias=''))
add('球棒',parts)
with (here/'sets.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow('来源 ID 原片段 控制器或定义 层 状态 处理 套内位置'.split());w.writerows(audit)
(out/'ActionSets.json').write_text(json.dumps(dict(sets=sets),ensure_ascii=False,indent=1)+'\n',encoding='utf8')
