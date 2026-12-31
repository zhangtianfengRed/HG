"""Cross-check both selectors and simulate normalized exit thresholds offline."""
import csv,json,math,re
from pathlib import Path
here=Path(__file__).resolve().parent
a=here.parents[1]/'recreation/Recovered/Assets'
stream=a/'StreamingAssets'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
root=stream/'GearMotion'
sets=read(root/'ActionSets.json')['sets']
menu=(a/'Resources/GearActionMenu.prefab').read_text(encoding='utf8')
keys=set(re.findall(r'group: 4\s+source: "(.*?)"\s+id: "(.*?)"',menu))
local=(a/'Restored/SourceWardrobeLocal.cs').read_text(encoding='utf8')
hidden=set(re.findall(r'\("(\w+)","([^"]+)"\)',local.split('hiddenMotionButtons=new')[1].split('};')[0]))
assert len(hidden)==16
hidden.update(re.findall(r'\("(\w+)","([^"]+)"\)',local.split('sharedHiddenMotions=new')[1].split('};')[0]))
assert len(hidden)==91
excluded_sets={(t['source'],t['title']) for t in sets if all((t['source'],p['menu']) in hidden for p in t['parts'])}
assert excluded_sets=={('Roxanne','梯子'),('Roxanne','Borat')}
with (here/'sets.csv').open(encoding='utf-8-sig') as f:audit=list(csv.DictReader(f))
assert len(audit)==len({(r['来源'],r['ID']) for r in audit})==1768
seen=set()
ids=set()
timed=speeds=0
for src in dict.fromkeys(t['source'] for t in sets):
    states=read(root/(src+'.json'))['states']
    catalog={} if src=='Missions' else {x['id']:x for x in read(stream/src/'catalog.json')['animations']}
    entries={}
    for t in (v for v in sets if v['source']==src):
        parts=t['parts']
        assert len(parts)>=2 and len({p['label'] for p in parts})==len(parts),t['title']
        for p in parts:
            i=p['id']
            assert (src,p['menu']) in keys
            entries.setdefault(p['menu'],t)
            if p['state']<0:
                assert src=='NTRMaster' and t['title']=='球棒'
                continue
            assert ((src,i) in hidden)==((src,t["title"]) in excluded_sets)
            assert (src,p['state']) not in seen
            seen.add((src,p['state']))
            s=states[p['state']]
            assert s['id']==i
            ids.add((src,i))
            if catalog:assert not catalog[i].get('hidden')
            if p['alias']:
                alias=p['alias']
                assert (src,alias) in keys and alias not in entries
                entries[alias]=t
                ids.add((src,alias))
                raw=next(x for x in states if x['id']==alias)
                for k in ('rate','loop','origin'):assert raw[k]==s[k]
                for k in ('path','file','gate','duration'):assert catalog[i].get(k)==catalog[alias].get(k),(i,k)
            for e in s['edges']:
                if e['auto'] or e['exitTime']<=0 or not any(q['state']==e['to'] for q in parts):continue
                timed+=1
                for now in (0,.65,1.2,3.97):
                    exit=e['exitTime']
                    if s['loop'] and exit<1 and now>=exit:exit+=math.floor(now-exit)+1
                    if exit<=now:continue
                    for fps in (24,60,120):
                        hit=now+math.ceil((exit-now)*fps)/fps
                        assert exit-1e-6<=hit<exit+1/fps+1e-6
            if p['speed']:
                for q in parts:
                    if q==p or not q['speed']:continue
                    speeds+=1
                    shift=states[q['state']].get('offset',0)
                    for phase in (.01,.45,.99):assert abs(((phase-shift)%1+shift)%1-phase)<1e-5
        assert entries[parts[0]['menu']] is t
    print(src,len(entries),'menu IDs;',len({id(t) for t in entries.values()}),'cards')
assert ids=={(r['来源'],r['ID']) for r in audit if r['套内位置']}
assert len(sets)==282 and len(ids)==1350
assert all(len(t['parts'])==6 for t in sets if t['source']=='HypnoWorker' and re.fullmatch('P[0-9]+',t['title']))
assert len([t for t in sets if t['source']=='LoveRoom'])==104
assert not any((r['来源'],r['ID']) in ids for r in audit if r['状态'].endswith((' Dress',' Strip')))
print('Human entries:',len(ids),'in sets;',len(audit)-len(ids),'independent. Six bat tracks use the prop controller.')
print('Timed conditional edges modeled at 24/60/120 fps:',timed,'; ordered speed pairs:',speeds)
print('Static validation only. No compilation, Unity execution or visual acceptance.')
