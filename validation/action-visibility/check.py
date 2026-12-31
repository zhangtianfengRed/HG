"""Verify manual-list exclusions against live clips without launching Unity."""
from pathlib import Path
import csv,json,re
import tree_sitter as ts, tree_sitter_c_sharp as cs
D=Path(__file__).resolve().parent
P=D.parents[1]
A=P/'recreation/Recovered/Assets'
def read(p):return p.read_text(encoding='utf-8-sig')
script=A/'Restored/SourceWardrobeLocal.cs'
src=read(script)
assert not ts.Parser(ts.Language(cs.language())).parse(script.read_bytes()).root_node.has_error
skip='if(!facial && (HiddenInMotionMenus(owner.source,clip.id)'
loop=src.split('foreach(var clip in owner.catalog.animations){')[1].split('motionLabels=new')[0]
assert loop.index('if(clip.hidden)')<loop.index(skip)<loop.index('entries.Add(')
assert src.index('Filter();')<src.index('DrawPages(ref scroll);')
block=src.split('sharedHiddenMotions=new')[1].split('};')[0]
shared=set(re.findall(r'\("(\w+)","([^"]+)"\)',block))
assert len(shared)==75 and all(s=='Roxanne' for s,i in shared)
ui=read(A/'Restored/GearActionMenu.cs')
assert not ts.Parser(ts.Language(cs.language())).parse(ui.encode()).root_node.has_error
assert 'e.group==4 && !e.expression && SourceWardrobe.HiddenInMotionMenus(e.source,e.id)' in ui
assert 'Included(Entry e)=>!HiddenMotion(e)' in ui and ui.count('Included(e)')==3
assert ui.index('if(!Included(e))continue;')<ui.index('cards.Add(e,set);')
block+=src.split('hiddenMotionButtons=new')[1].split('};')[0]
rows=re.findall(r'\("(\w+)","([^"]+)"\), // ([^\r\n]+)',block)
hidden={(s,i):n for s,i,n in rows}
assert len(hidden)==len(rows)==91
menu=read(A/'Resources/GearActionMenu.prefab')
inventory=list(csv.reader(read(P/'服装资源明细.csv').splitlines()))
for source,count in [('Roxanne',90),('NTRMaster',1)]:
    doc=json.loads(read(A/'StreamingAssets'/source/'catalog.json'))
    clips=doc['animations']+doc.get('local',[])
    selected=[c for c in clips if (source,c['id']) in hidden]
    assert len(selected)==len(set(c['id'] for c in selected))==count
    for clip in selected:
        key=clip['id']
        assert hidden[source,key]==clip['name'] and not clip.get('hidden')
        assert clip.get('part') or not (clip.get('faceOnly') or clip.get('face'))
        assert any(r[0]==source and r[1].split(' / ')[-1]==clip['name'] and r[2]==key for r in inventory)
        assert f'source: "{source}"\n    id: "{key}"' in menu
    remaining={c['name'] for c in clips if not c.get('hidden') and (source,c['id']) not in hidden}
    if source=='Roxanne':
        assert {'Walk','WalkFwdHideP2','FlauntCoat','FlauntPantaloni','BoxHold_Flash_Start'}<=remaining
        assert [c['id'] for c in clips if c['name']=='Take 001' and (source,c['id']) not in hidden]==['sharedassets1.assets:3137']
        assert sum(c['name']=='Take 001' for c in selected)==5
    else:assert 'HandBat_Idle' in remaining
    print(source,count,'clip IDs excluded from local list, all retained in prefab and catalog')
sets=json.loads(read(A/'StreamingAssets/GearMotion/ActionSets.json'))['sets']
cards=[]
for t in sets:
    parts={(t['source'],p['menu']) for p in t['parts']}
    if shared & parts:
        assert parts<=shared
        cards.append(t['title'])
        shared-=parts
assert sorted(cards)==['Borat','梯子'] and len(shared)==63
print('E menu: 63 single actions and 2 complete sets hidden, 16 local-only exclusions unchanged')
assert '"Crouch_Walk"' in read(A/'Restored/GearLabActions.cs')
assert 'c.name=="HandBat_"+state' in read(A/'Restored/SourceWardrobe.cs')
print('C# syntax, exact clip names, inventory, nearby actions, locomotion and prop references OK')

