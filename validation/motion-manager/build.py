"""Build only preview routing metadata. Never import a donor controller, behaviour or event."""
import csv,json,re,uuid,collections
from pathlib import Path
import UnityPy
here=Path(__file__).resolve().parent
root=here.parents[1]
assets=root/'recreation/Recovered/Assets'
stream=assets/'StreamingAssets'
out=stream/'GearMotion'
def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))
def evidence(src,name):
    return read(root.parent/src/'evidence'/(name+'.json'))
def meta(path):
    p=Path(str(path)+'.meta')
    if not p.exists():
        guid=uuid.uuid5(uuid.NAMESPACE_URL,'gearlab/'+path.relative_to(assets).as_posix()).hex
        folder='folderAsset: yes\n' if path.is_dir() else ''
        p.write_text(f'fileFormatVersion: 2\nguid: {guid}\n{folder}DefaultImporter:\n  externalObjects: {{}}\n',encoding='utf8')
def data_dir(src,folder):
    return Path((root.parent/src/'input/source.txt').read_text(encoding='utf-8-sig').strip())/(folder+'_Data')
def load(base,keys):
    files={}
    for key in keys:
        f,n=key.split(':')
        if f not in files:
            files[f]=UnityPy.Environment().load_file(str(base/f))
        db=files[f]
        tree=db.objects[int(n)].read_typetree()
        refs=[f]+[Path(x.path).name for x in db.externals]
        yield key,tree,[refs[q['m_FileID']]+':'+str(q['m_PathID']) for q in tree['m_AnimationClips']]
def controllers(src):
    if src=='HypnoWorker':
        t=evidence('hypnoworker','hc')
        yield 'resources.assets:17672',t,[('sharedassets0.assets' if p['m_FileID'] else 'resources.assets')+':'+str(p['m_PathID']) for p in t['m_AnimationClips']]
    elif src=='Roxanne':
        for n in (3246,3245,3244):
            t=evidence('roxanne','controller'+str(n))
            yield 'sharedassets1.assets:'+str(n),t,[('resources.assets' if p['m_FileID'] else 'sharedassets1.assets')+':'+str(p['m_PathID']) for p in t['m_AnimationClips']]
    elif src=='LoveHotel':
        keys=[]
        for i in (2,3,4,7):
            actor=next(r for r in evidence('lovehotel','level'+str(i))['an'].values() if r['path'].split('/')[-1]=='Tina')
            assert actor['avatar']=='sharedassets2.assets:496'
            keys.append(actor['ctrl'])
        yield from load(data_dir('lovehotel','lovehotel'),keys)
    elif src=='NTRMaster':
        refs=evidence('ntr-master','controllers')
        keys=[k for k,c in refs.items() if re.match('Character|AV_Character|ShinanoUncleH1',c['name'])]
        yield from load(data_dir('ntr-master','NTR Master'),keys)
    elif src=='LoveRoom':
        keys=sorted({d['sourceFemaleController'] for d in definitions.values()}-{''})
        yield from load(data_dir('love-room','LoveRoomPlayer'),keys)
    elif src=='Missions':
        yield from load(root.parent/'secret-missions/extracted',['sharedassets1.assets:641'])

def catalog(src):
    if src=='Missions':
        c=read(root/'validation/mission-probe/source.json')['clips']
        extra=read(assets/'Resources/MissionsPlus/Clips.json')['clips']
        return {x['id']:x for x in c+extra if 'bindings' not in x or 95 in x['bindings']}
    return {x['id']:x for x in read(stream/src/'catalog.json')['animations'] if x.get('file') and not x.get('faceOnly') and not x.get('face')}

def describe(names,conditions):
    ops={1:'开',2:'关',3:'>',4:'<',6:'=',7:'≠'}
    result=[]
    for c in conditions:
        q=c['data']
        mode=q['m_ConditionMode']
        result.append(names.get(q['m_EventID'],str(q['m_EventID']))+ops.get(mode,'?')+('' if mode in (1,2) else f"{q['m_EventThreshold']:g}"))
    return ' & '.join(result)

def build(src):
    clips=catalog(src)
    rows=[]
    unresolved=collections.Counter()
    for key,t,ids in controllers(src):
        names=dict(t['m_TOS'])
        if src=='Missions':assert t['m_Name']=='StarterAssetsThirdPerson'
        if src=='LoveHotel':assert t['m_Name'].startswith('Girl_')
        for layer,m in enumerate(t['m_Controller']['m_StateMachineArray']):
            machine=m['data']
            states=[q['data'] for q in machine['m_StateConstantArray']]
            groups=collections.defaultdict(list)
            for i,q in enumerate(states):
                name=names.get(q['m_NameID']) or str(q['m_NameID'])
                found=set()
                for tree in q['m_BlendTreeConstantArray']:
                    for node in tree['data']['m_NodeArray']:
                        n=node['data']
                        index=n['m_ClipID']
                        if not 0<=index<len(ids):continue
                        clip=ids[index]
                        if clip not in clips or clip in found:continue
                        if src=='LoveRoom' and refs.get(clip)!=key:continue
                        found.add(clip)
                        group=''
                        if src=='HypnoWorker':
                            prefix=re.match(r'P\d+|G_talk-[a-z]+',name)
                            if prefix:group=prefix[0]
                        groups[i].append(len(rows))
                        rows.append(dict(id=clip,controller=t['m_Name'],origin=key,layer=layer,index=i,
                            name=name,group=group,loop=q['m_Loop'],rate=q['m_Speed']/(n['m_Duration'] or 1),
                            mirror=q['m_Mirror']!=n['m_Mirror'],offset=q['m_CycleOffset']+n['m_CycleOffset'],
                            parameter=names.get(q['m_SpeedParamID'],''),edges=[]))
            for i,indices in list(groups.items()):
                transitions=[v['data'] for v in states[i]['m_TransitionConstantArray']]
                for tr in transitions:
                    target=tr['m_DestinationState']
                    if target not in groups:
                        unresolved['empty/filtered' if target<len(states) else 'indirect']+=1
                        continue
                    cond=describe(names,tr['m_ConditionConstantArray'])
                    for j in indices:
                        for k in groups[target]:
                            if j==k:continue
                            auto=not cond and tr['m_HasExitTime'] and len(groups[target])==1 and tr['m_ExitTime']>0
                            rows[j]['edges'].append(dict(to=k,condition=cond,auto=auto,
                                exitTime=tr['m_ExitTime'] if tr['m_HasExitTime'] else -1,
                                fade=tr['m_TransitionDuration'],seconds=tr['m_HasFixedDuration'],offset=tr['m_TransitionOffset']))
    bound={r['id'] for r in rows}
    if src=='LoveRoom':
        poses=next(iter(evidence('love-room','LovePoseCatalog').values()))['poses']
        for cid,c in clips.items():
            if cid in bound:continue
            if cid.startswith('pose-'):
                group,kind=cid.rsplit('-',1)
                p=poses[int(group.split('-')[1])]
                origin=p[kind]
                d=definitions[origin]
                assert c['path']==clips[d['femaleClip']]['path']
                rate=p['defaultSpeed']
                label={'action':'常速','slowAction':'慢速','fastAction':'快速'}[kind]
            else:
                group=''
                origin=byclip[cid]
                d=definitions[origin]
                rate=d['recommendedSpeed']
                label=d['femaleStateName']
            rows.append(dict(id=cid,name=label,controller='姿势配置' if group else '动作配置',
                origin=origin,group=group,loop=d['allowLoop'],rate=rate,edges=[],layer=0,index=0,configured=True))
    for r in rows:
        r['clip']=clips[r['id']]['name']
        if sum(e['auto'] for e in r['edges'])>1 or r.get('mirror') or not r['rate']:
            for e in r['edges']:e['auto']=False
        for e in r['edges']:
            dest=rows[e['to']]
            if dest.get('mirror') or dest.get('rate')==0:e['auto']=False
    missing=set(clips)-{r['id'] for r in rows}
    print(src,len(clips),'bindings',len(rows),'controller IDs',len(bound),'unbound',len(missing),[clips[k]['name'] for k in sorted(missing)][:6],
          'edges',sum(len(r['edges']) for r in rows),'auto',sum(e['auto'] for r in rows for e in r['edges']),'skipped',dict(unresolved))
    dst=out/(src+'.json')
    dst.write_text(json.dumps(dict(source=src,states=rows),ensure_ascii=False,allow_nan=False,separators=(',',':')),encoding='utf8')
    meta(dst)

if __name__=='__main__':
    out.mkdir(exist_ok=True)
    meta(out)
    for src in ('HypnoWorker','Roxanne','LoveHotel','NTRMaster','LoveRoom','Missions'):
        if src=='LoveRoom':
            definitions=evidence('love-room','CoupleActionDefinition')
            byclip={d['femaleClip']:k for k,d in definitions.items()}
            refs={d['femaleClip']:d['sourceFemaleController'] for d in definitions.values()}
        build(src)
