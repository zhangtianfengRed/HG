"""Offline routing, bundle, syntax and timing checks. No player or Unity execution."""
from build import *
import math,hashlib
import tree_sitter as ts,tree_sitter_c_sharp as cs
parser=ts.Parser(ts.Language(cs.language()))
runtime=assets/'Restored'
files=[runtime/(n+'.cs') for n in ('GearMotion','MissionsPreview','MissionsWardrobe','SourceWardrobe','SourceWardrobeLocal','GearLabActions','GearActionMenu','SourceWardrobeActions','GearLabFaces','GearLab')]
for p in files:
    assert not parser.parse(p.read_bytes()).root_node.has_error,p
    assert Path(str(p)+'.meta').exists()
print('C# syntax OK',len(files),'scripts')
code='\n'.join(p.read_text(encoding='utf-8-sig') for p in files)
for need in ['Model.fireEvents=false','stage.BindMotion(source,clip.id','BindMission(info.id)','if(HasMotionState){AdvanceMotion(delta);return;}',
             'stage.SourceTime-playing.begin','ClearMotion();','if(graph.IsValid())graph.Destroy();','Figure.stage.DrawRoutes()',
             'SetSourcePlayable(mixer)','switchRate<0?time<=switchTime:time>=switchTime','state.edges.FirstOrDefault(e=>e.auto)']:
    assert need in code,need
counts=[0]*5
local=manual=faces=0
rows=[]
for src,num in zip(('HypnoWorker','Roxanne','LoveHotel','NTRMaster','LoveRoom','Missions'),(167,329,125,160,772,215)):
    doc=read(out/(src+'.json'))
    ss=doc['states']
    clips=catalog(src)
    assert len(clips)==num and doc['source']==src and {s['id'] for s in ss}==set(clips)
    if src!='Missions':
        data=read(stream/src/'catalog.json')
        visible=[x for x in data.get('local',[]) if not x.get('hidden')]
        local+=len(visible)
        manual+=sum(bool(x.get('manual')) for x in visible)
        faces+=len(data['animations'])-num
        for file in {c['file'] for c in clips.values()}:
            pack=UnityPy.load(str(stream/src/file))
            container=pack.container
            for cid,c in clips.items():
                if file!=c['file']:continue
                assert not c.get('hidden')
                obj=container[c['path']].read()
                assert any(b.typeID==95 for b in obj.m_ClipBindingConstant.genericBindings) and not obj.m_Events
                if not cid.startswith('pose-'):assert obj.m_Name==c['name'],cid
                if c.get('finish',0)>0:
                    assert 0<=c['begin']<c['finish']<=obj.m_MuscleClip.m_StopTime+.002,cid
        if src=='HypnoWorker':
            pairs=collections.defaultdict(list)
            for s in ss:
                if s['name'].endswith('_Piston'):pairs[s['name']].append(s)
            assert len(pairs)==25
            for pair in pairs.values():
                a,b=pair
                assert a['index']==b['index'] and a['id']!=b['id']
                assert clips[a['id']]['file']==clips[b['id']]['file']
        if src=='LoveRoom':
            assert sum(bool(s.get('configured')) for s in ss)==685
            groups=collections.Counter(s['group'] for s in ss if s['group'])
            assert collections.Counter(groups.values())=={3:104,1:60}
            assert next(s for s in ss if s['id']=='sharedassets1.assets:2542')['configured']
    else:
        pack=UnityPy.load(str(assets/'Resources/Missions/Motions.bytes'))
        original={x.m_Name:x for x in (a.read() for a in pack.container.values())}
        assert len(original)==30
        pack=UnityPy.load(str(assets/'Resources/MissionsPlus/ExtraClips.bytes'))
        ctn=pack.container
        for c in clips.values():
            if 'slot' in c:assert ctn['assets/probeslots/'+c['slot']+'.anim'].read().m_Name==c['name']
            else:assert c['name'] in original
        extras=set(re.findall(r'"([^"]+)"',code.split('string[] extras={')[1].split('};')[0]))
        dedicated=set(original)-extras
        assert len(dedicated)==14
        for name in sorted(dedicated):
            s=next(s for s in ss if s['clip']==name and s['layer']==1)
            obj=original[name]
            marker,=[e.time for e in obj.m_Events if e.functionName=='OnRemovalAnimationEvent']
            length=obj.m_MuscleClip.m_StopTime
            rate=s['rate']
            assert (rate<0)==('dress' in name.lower()) and 0<marker<length
            for fps in (24,60,120):
                start=length-.0001 if rate<0 else 0
                steps=math.ceil(length*fps/abs(rate))+1
                hits=[i for i in range(steps) if (start+i*rate/fps-marker)*rate>=0]
                assert hits and hits[0]>0 and abs(start+hits[0]*rate/fps-marker)<=abs(rate)/fps+1e-5
        assert all(ss[e['to']]['clip'] not in dedicated for s in ss if s['clip'] not in dedicated for e in s['edges'])
        print('14 wear markers, signed rates, modeled crossings at 24/60/120 fps OK')
    paths=automatic=0
    for i,s in enumerate(ss):
        assert s['clip']==clips[s['id']]['name'] and math.isfinite(s['rate'])
        assert sum(e['auto'] for e in s['edges'])<=1
        for e in s['edges']:
            assert 0<=e['to']<len(ss) and e['to']!=i
            target=ss[e['to']]
            assert s['origin']==target['origin'] and s['layer']==target['layer']
            paths+=1
            if e['auto']:
                assert not e['condition'] and e['exitTime']>0 and s['rate'] and not s.get('mirror') and not target.get('mirror')
                automatic+=1
        seen=set()
        j=i
        while (e:=next((e for e in ss[j]['edges'] if e['auto']),None)):
            assert j not in seen,(src,j)
            seen.add(j)
            j=e['to']
        rows.append([src,s['id'],s['clip'],s['origin'],s['controller'],s['layer'],s['index'],s['name'],s['rate'],s['loop'],s.get('mirror',False),len(s['edges']),next((ss[e['to']]['name'] for e in s['edges'] if e['auto']),'')])
    values=(num,len({s['id'] for s in ss if not s.get('configured')}),len(ss),paths,automatic)
    print(src,'clips, controller-matched, bindings, direct paths, automatic:',*values,flush=True)
    counts=[a+b for a,b in zip(counts,values)]
assert (local,manual,faces)==(60,50,141)
print('Local tracks',local-manual,'manual',manual,'separate face entries',faces)
print('Total:',*counts,'No automatic cycles or cross-controller edges.')
with (here/'bindings.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow('来源 片段ID 片段 控制器或定义ID 控制器或配置 层 状态号 状态 速度 循环 来源镜像 直接目标数 自动目标'.split());w.writerows(rows)
managed=files+[Path(str(files[0])+'.meta'),Path(str(out)+'.meta')]+sorted(out.glob('*'))
with (here/'manifest.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['path','sha256'])
    for p in managed:w.writerow([p.relative_to(assets).as_posix(),hashlib.sha256(p.read_bytes()).hexdigest()])
print('Static checks complete. No compilation, Unity execution or visual acceptance.')
