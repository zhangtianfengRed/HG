"""Build preview-only facial routing from player controllers and source data. No donor code runs."""
from build import *
import struct
menu=(assets/'Resources/GearActionMenu.prefab').read_text(encoding='utf8')
entries={}
for chunk in menu.split('  - key: ')[1:]:
    fields=dict(re.findall(r'^    (source|id|suggestion|expression|faceAt|group): (.*)$',chunk,re.M))
    if fields.get('group')=='4':
        entries[json.loads(fields['source']),json.loads(fields['id'])]=fields
faces={k for k,v in entries.items() if v['expression']=='1' and int(v['faceAt'])>=0}
routes=[];audit=[];pools=[]
def add(track='',why='',origin=None,pool=0,loop=False,rate=1):
    if track:assert (origin or src,track) in faces,(src,track)
    routes.append(dict(source=src,state=index,id=x['id'],origin=origin or src,track=track,pool=pool,loop=loop,rate=rate))
    audit.append([src,index,x['id'],x['controller'],x['name'],why,origin or src,track,pool])
def nodes(q,ids):
    return [ids[n['data']['m_ClipID']] for tree in q['m_BlendTreeConstantArray'] for n in tree['data']['m_NodeArray'] if n['data']['m_ClipID']<len(ids)]
def triggers(machine,names):
    for tr in machine['m_AnyStateTransitionConstantArray']:
        t=tr['data']
        yield t['m_DestinationState'],describe(names,t['m_ConditionConstantArray'])
def bands(condition):
    bits=condition.split(' & ')
    if bits[0] not in ('Extract开','Shoot开','Insert开'):return set()
    valid=set(range(5))
    for term in bits[1:]:
        m=re.fullmatch(r'Speed([<>])(\d+)',term)
        if not m:return set()
        valid={i for i in valid if (i+.5<float(m[2]) if m[1]=='<' else i+.5>float(m[2]))}
    return {(bits[0],i) for i in valid}
def ntr_routes():
    pairs={}
    for key,t,ids in controllers('NTRMaster'):
        names=dict(t['m_TOS']);ctrl=t['m_Controller']
        layers=[names.get(l['data']['m_Binding']) for l in ctrl['m_LayerArray']]
        machines=[m['data'] for m in ctrl['m_StateMachineArray']]
        layer='ExpressionMoe' if t['m_Name'] in ('CharacterFootjob_Moe','CharacterCowgirlFace_Two') else 'Expression'
        if layer not in layers:continue
        fm=machines[layers.index(layer)]
        for i,condition in triggers(machines[0],names):
            valid=bands(condition)
            if not valid:continue
            hits=[(j,c) for j,c in triggers(fm,names) if valid<=bands(c)]
            if len(hits)!=1:continue
            j,match=hits[0];q=fm['m_StateConstantArray'][j]['data']
            clips=nodes(q,ids)
            if len(clips)!=1 or ('NTRMaster',clips[0]) not in faces:continue
            pairs[key,i]=(clips[0],layer+' '+condition+' → '+match+' / '+names[q['m_NameID']],q['m_Loop'],q['m_Speed'])
    return pairs
def hotel_routes():
    result={}
    for key,t,ids in controllers('LoveHotel'):
        names=dict(t['m_TOS']);ctrl=t['m_Controller']
        layer=ctrl['m_LayerArray'][1]['data']
        assert layer['m_DefaultWeight']==1
        machine=ctrl['m_StateMachineArray'][1]['data']
        for j,row in enumerate(machine['m_StateConstantArray']):
            q=row['data'];name=names[q['m_NameID']];clips=nodes(q,ids)
            if len(clips)==1 and ('LoveHotel',clips[0]) in faces:
                if j==machine['m_DefaultState']:result[key,'default']=clips[0]
                if name in ('Idle1','Idle2'):result[key,name]=clips[0]
    return result
for src in ('HypnoWorker','Roxanne','LoveHotel','NTRMaster','LoveRoom','Missions'):
    states=read(out/(src+'.json'))['states']
    if src=='HypnoWorker':
        data=bytes.fromhex(evidence('hypnoworker','motion-sets')['194376'])
        # Reuse existing preview cues from P1 by controller role, including shared After clips.
        groups=[s for s in read(out/'ActionSets.json')['sets'] if s['source']==src and re.fullmatch(r'P\d+',s['title'])]
        assert len(groups)==25
        roles={p['state']:p['label'] for s in groups for p in s['parts']}
        reference=next(s for s in groups if s['title']=='P1')
        presetByRole={p['label']:json.loads(entries[src,p['menu']]['suggestion']) for p in reference['parts']}
        assert all(presetByRole[k] for k in ('准备','弱','强','结束','收尾'))
        presetByRole['进入']=presetByRole['准备']
        # ConversationMotionSet stores named mood choices. Target presets are approximations.
        cues={}
        for pos in range(0,len(data)-4,4):
            size=struct.unpack_from('<I',data,pos)[0]
            if not 2<=size<=30:continue
            token=data[pos+4:pos+4+size].decode('ascii','ignore')
            if token.startswith('G_'):base=token.removesuffix('_Loop').removesuffix('_End')
            elif token in ('Happy','Surprised','Angry','Thinking','Shy','Neutral','Bow','Wave'):
                cues.setdefault(base,[]).append(token)
        assert cues['G_talk-normal']==['Neutral','Happy'] and cues['G_talk-explain']==['Thinking','Neutral']
    if src=='Roxanne':
        script=(root.parent/'roxanne/analysis/refs/Emote_Controller.cs.txt').read_text(encoding='utf-8-sig')
        assert 'blinkCooldown = 5f' in script and 'Random.Range(13f, 17f)' in script
        assert all(('Roxanne','sharedassets1.assets:'+i) in faces for i in ('2800','2812'))
    if src=='NTRMaster':pairs=ntr_routes()
    if src=='LoveHotel':hotel=hotel_routes()
    if src=='LoveRoom':
        library=next(iter(evidence('love-room','LoveFaceLibrary').values()))['tracks']
        poses=next(iter(evidence('love-room','LovePoseCatalog').values()))['poses']
        for group in (1,2):
            tracks=['face-'+f['clip'] for f in library if f['group']==group]
            assert tracks and all((src,k) in faces for k in tracks)
            pools.append(dict(group=group,tracks=tracks))
        aliases={p['alias']:p['id'] for s in read(out/'ActionSets.json')['sets'] if s['source']==src for p in s['parts'] if p['alias']}
    if src=='Missions':
        clips=read(assets/'Resources/MissionsPlus/Clips.json')['clips']
        slots={c['id']:c['slot'] for c in clips}
        byname={c['name']:c['slot'] for c in clips}
        _,t,ids=next(controllers(src))
        machine=t['m_Controller']['m_StateMachineArray'][4]['data']
        assert set(nodes(machine['m_StateConstantArray'][2]['data'],ids))=={'sharedassets1.assets:'+str(i) for i in (432,427,426,431,428,425,424)}
    for index,x in enumerate(states):
        i=x['id'];name=x['name']
        entry=entries.get((src,slots.get(i,x['clip']) if src=='Missions' else i))
        if entry and int(entry['faceAt'])>=0:
            assert entry['expression']=='0'
            audit.append([src,index,i,x['controller'],name,'原片段自带曲线',src,i,0])
            continue
        if src=='HypnoWorker':
            if index in roles:
                role=roles[index]
                add(presetByRole[role],'Stage '+name+' / '+role+' / 沿用预览建议','LoveRoom')
                routes[-1]['phase']=True
                if role in ('弱','强'):
                    routes[-1]['partner']=presetByRole['强' if role=='弱' else '弱']
                continue
            base=name.removesuffix('_Loop').removesuffix('_End')
            if base not in cues:continue
            cue=cues[base]
            # Preserve a neutral ending when the source offers it.
            mood='Neutral' if name.endswith('_End') and 'Neutral' in cue else next((v for v in cue if v!='Neutral'),cue[0])
            reason='ConversationMotionSet #194376 '+','.join(cue)+' / 本体近似'
            if mood in ('Angry','Thinking'):
                target='Pose Eye Angry' if mood=='Angry' else 'Pose Eye Look Away'
                slot=next(c['slot'] for c in read(assets/'Resources/MissionsPlus/Clips.json')['clips'] if c['name']==target)
                add(slot,reason,'Missions')
            else:
                preset={'Happy':4,'Surprised':31,'Shy':14,'Bow':1,'Wave':1}.get(mood)
                add('preset-'+str(preset) if preset else '',reason,'LoveRoom')
        elif src=='Roxanne':
            add('sharedassets1.assets:2800','Emote_Controller 独立眨眼和呼吸 #2800 / #2812')
        elif src=='LoveHotel':
            key=x['origin']
            target=hotel.get((key,name)) or hotel.get((key,'default'))
            if target:add(target,'同控制器表情层 '+(name if (key,name) in hotel else '默认状态'),loop=True)
        elif src=='NTRMaster' and x['layer']==0 and (x['origin'],x['index']) in pairs:
            track,reason,loop,rate=pairs[x['origin'],x['index']]
            add(track,reason,loop=loop,rate=rate)
        elif src=='LoveRoom':
            pose=aliases.get(i,i)
            if pose.startswith('pose-'):
                group=poses[int(pose.split('-')[1])]['group']
                add(why='LoveFaceLibrary.Pool / 原姿势组',pool=group,loop=True)
        elif src=='Missions':
            c=x['clip']
            track=None
            if name=='Orgasm' or c=='Orgasm':track='Expression_Orgasm'
            elif 'FinishFrame' in c or 'EndFrame' in c or c=='Orgasm Frame':track='Expression_OrgasmRecovery'
            elif 'Finish' in c or c=='MasturbateEnd':track='Expression_Ecstatic'
            elif c.startswith('Shy '):track='Expression_Flustered'
            elif c=='Caught':track='FaceSurprised'
            elif re.search('Masturb|ClitRub|ChairEdgeLoop|Dildo Loop|DildoLoop|Wall Dildo',c):track='Expression_Excited'
            if track:add(byname[track],'原表情 '+track+' / 根据动作阶段近似',loop=True)
print('Rules',collections.Counter(r['source'] for r in routes),'pools',[(p['group'],len(p['tracks'])) for p in pools])
dst=out/'FaceRoutes.json'
dst.write_text(json.dumps(dict(routes=routes,pools=pools),ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf8')
meta(dst)
with (here/'face-routes.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow('来源 状态表索引 动作ID 控制器 状态 依据 表情来源 表情ID 同组池'.split());w.writerows(audit)
