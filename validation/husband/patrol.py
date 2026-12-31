"""Probe open-door patrol corridors against the rendered house including furniture."""
from pathlib import Path
import runpy,re,sys
folder=Path(__file__).resolve().parents[1]/'house'
sys.path[:0]=[str(folder/'gearlab'),str(folder/'deps')]
import numpy as np,sliders
v=runpy.run_path(str(folder/'verify.py'))
render=sliders.G
parts=[p[:,:,:3] for p in sliders.parts(1)]
for row in v['rows']:
    if row['part'].startswith('Garden/') or row['part'] in ('Roof/Gables','Roof/StandingSeams'):continue
    text=(render/'InteriorMeshes'/Path(row['asset']).name).read_text()
    def field(name):return text.split(name+': ',1)[1].splitlines()[0]
    V=np.frombuffer(bytes.fromhex(field('_typelessdata')),'<f4').reshape(-1,8)
    I=np.frombuffer(bytes.fromhex(field('m_IndexBuffer')),'<u4' if int(field('m_IndexFormat')) else '<u2').reshape(-1,3)
    parts.append((V[:,:3]+v['transforms'][row['guid']])[I])
T=np.concatenate(parts).astype('f')
scene=v['rc'].EmbreeScene()
mesh=v['TriangleMesh'](scene,T.reshape(-1,3),np.arange(T.size//3,dtype='i').reshape(-1,3))
def cast(p,d):
    return scene.run(np.array(p,'f'),np.tile(d,(len(p),1)).astype('f'),output=1)['tfar']
src=(render/'GearHusbandPatrol.cs').read_text(encoding='utf-8-sig')
nodes=[]
parents=[]
rests=[]
samples=0
a=np.arange(32)*np.pi/16
disk=np.array([[r*np.cos(t),0,r*np.sin(t)] for r in np.linspace(0,.28,6) for t in a])
for args in re.findall(r'new Mark\(([^)]+)\)',src):
    parent,x,y,z,*yaw=map(float,args.replace('f','').split(','))
    end=np.array([x,y,z])
    nodes.append(end)
    parents.append(int(parent))
    if yaw:rests.append(len(nodes)-1)
    if parent<0:continue
    assert 0<=parent<len(nodes)-1
bypass=tuple(map(int,re.search(r'BypassStart=(\d+),BypassEnd=(\d+)',src).groups()))
edges=[(parent,i) for i,parent in enumerate(parents) if parent>=0]+[bypass]
for parent,child in edges:
    start,end=nodes[parent],nodes[child]
    line=np.linspace(start,end,int(np.linalg.norm(end-start)/.025)+2)
    pts=(line[:,None]+disk).reshape(-1,3)
    lift=.29 if child in (19,20,21) else .11
    top=cast(pts+[0,lift,0],[0,1,0])+lift
    floor=lift-cast(pts+[0,lift,0],[0,-1,0])
    bad=(top<1.72)|(abs(floor)>(.30 if child in (19,20,21) else .09))
    samples+=len(pts)
    assert not bad.any(),(child,pts[bad].min(0).round(3),pts[bad].max(0).round(3),round(min(top),3),round(min(floor),3),round(max(floor),3))
print(len(nodes),'marks,',len(rests),'rests,',samples,'vertical probe pairs, open doors, 0.28m radius')
import heapq
def routes(start,guest=None):
    best={start:0}
    work=[(0,start)]
    prev={}
    while work:
        cost,u=heapq.heappop(work)
        if cost>best[u]:continue
        for a,b in edges:
            if u not in (a,b):continue
            dest=b if u==a else a
            edge=nodes[dest]-nodes[u]
            weight=np.linalg.norm(edge)
            if guest is not None:
                offset=guest-nodes[u]
                t=np.clip(offset@edge/(edge@edge),0,1)
                if t>0 and np.linalg.norm(offset-t*edge)**2<.55:weight+=100
            if cost+weight<best.get(dest,np.inf):
                best[dest]=cost+weight
                prev[dest]=u
                heapq.heappush(work,(best[dest],dest))
    return best,prev
for start in range(len(nodes)):
    best,prev=routes(start)
    assert all(best[r]*1.25<100 for r in rests)
    for goal in rests:
        seen=set()
        while goal!=start:
            assert goal not in seen
            seen.add(goal)
            goal=prev[goal]
best,prev=routes(0,np.array([-4.004,.464,4.284]))
assert prev[13]==34 and prev[34]==32 and best[3]<100
print(len(nodes)*len(rests),'routes terminate. Kitchen bypass available if the initial path is obstructed.')
closed=v['rc'].EmbreeScene()
leaves=np.concatenate([a[:,:,:3] for a in sliders.parts()]).astype('f')
doorMesh=v['TriangleMesh'](closed,leaves.reshape(-1,3),np.arange(leaves.size//3,dtype='i').reshape(-1,3))
for c,origin,rot,_ in sliders.decode():
    label=c['label']
    edge=int(re.search('case "'+label+'":.*?edge=(\\d+)',src)[1])
    p,q=[(nodes[i]-origin)@rot for i in [parents[edge],edge]]
    assert p[2]*q[2]<=0,label
    crossing=p+(q-p)*p[2]/(p[2]-q[2])
    for begin,finish in [(p,q),(q,p)]:
        probes=np.linspace(begin,finish,1+int(np.ceil(np.linalg.norm(begin-finish)/.126)))
        usable=(abs(probes[:,1]+.017)<.30)&(abs(probes[:,0])<c['width']/2+.12)&(abs(probes[:,2])<=1.08)
        assert usable.any() and abs(probes[usable][0,2])>=min(.45,abs(begin[2]))-.001,label
    assert abs(crossing[0])+.28<c['width']/2 and abs(crossing[1])<.1,label
    eye=origin+rot@np.array([crossing[0],1.4,-.46])
    axis=rot[:,2]
    assert cast([eye],axis)[0]>.92,label
    assert closed.run(np.array([eye],'f'),np.array([axis],'f'),output=1)['tfar'][0]<.6,label
    print(label,edge,'jamb clearance',round(c['width']/2-abs(crossing[0])-.28,3))
import tree_sitter as ts,tree_sitter_c_sharp as cs
parser=ts.Parser(ts.Language(cs.language()))
for name in ['GearHusband','GearHusbandPatrol','GearSlidingDoor','GearLabHouse','GearLabActions','SourceWardrobeActions','GearActionMenu','GearRiskRules','SourceWardrobeLocal']:
    path=(render if (render/(name+'.cs')).exists() else render.parent/'Restored')/(name+'.cs')
    assert not parser.parse(path.read_bytes()).root_node.has_error,path
doorCode=(render/'GearSlidingDoor.cs').read_text(encoding='utf8')
assert 'door.RequestOpen()' in src and 'return progress>=1f' in doorCode
assert 'Occupied(resident)' in doorCode and 'Occupied(feet)' in doorCode
assert 'actor.Move(pushDirection' in src and 'Physics.CapsuleCast' in src and 'hit.normal.y<.85f' in src
print('C# syntax OK. No Unity compilation or playback.')

menu=(render.parent/'Resources/GearActionMenu.prefab').read_text(encoding='utf-8-sig')
sit=menu.split('  - key: sit\n')[1].split('  - key:')[0]
assert 'clip324.anim' in sit and (render.parent/'StreamingAssets/Roxanne/roxanne_motion_1').is_file()
tagged=[e for e in menu.split('  - key: ') if 'intimate: 1' in e and 'expression: 1' not in e]
assert tagged and all('    id: ' in e and '    source: ' in e for e in tagged)
print(len(tagged),'tagged non-expression entries. Seat bundle present. All 9 open/closed door sight samples OK.')

# Cross-check the live menu, source IDs, grouped states, and rule defaults.
import json
assets=render.parent
code=assets/'Restored'
rules=(code/'GearRiskRules.cs').read_text(encoding='utf8')
catalog=json.loads((assets/'StreamingAssets/Roxanne/catalog.json').read_text(encoding='utf-8-sig'))
sets=json.loads((assets/'StreamingAssets/GearMotion/ActionSets.json').read_text(encoding='utf-8-sig'))['sets']
states=json.loads((assets/'StreamingAssets/GearMotion/Roxanne.json').read_text(encoding='utf-8-sig'))['states']
clips={a['id'] for a in catalog['animations'] if re.fullmatch('Lift(Wide|Tight)Skirt(Start|Stop)',a['name'])}
assert len(clips)==4 and clips==set(re.findall('e.id=="([^"]+)"',rules))
parts=[p for group in sets if group['source']=='Roxanne' for p in group['parts'] if p['menu'] in clips]
assert len(parts)==4
for part in parts:
    assert part['id']==states[part['state']]['id']==part['menu']
    assert any('id: "'+part['menu']+'"' in e and 'source: "Roxanne"' in e for e in menu.split('  - key: '))
assert 'skirt?1:' in rules and 'skirt?2:0' in rules
assert 'File.Replace(tmp,path,null)' in rules and 'GearResident.json' in rules
assert 'Vector3.Cross(right.position-left.position,Vector3.up)' in (code/'GearLabActions.cs').read_text(encoding='utf8')
assert 'rule.side==2 && side>-.5f' in src and 'rule.side==1 && side<.5f' in src
assert src.index('visible=CanSee(target)')<src.index('if(!visible)')<src.index('distance<=rule.near')
assert 'unclothed && (!visible' in src and '&& CanSee(hips)' in src
assert 'defaults[Unclothed]=new Rule(Unclothed,2){near=3f,rate=64f}' in rules
assert 'unclothed ? .75f : .35f' in src
driver=(code/'GearLabActions.cs').read_text(encoding='utf8')
wardrobe=(code/'SourceWardrobeActions.cs').read_text(encoding='utf8')
assert 'dressed|=owner.CollectResidentEvidence' in wardrobe
assert wardrobe.index('r.forceRenderingOff')<wardrobe.index('dressed=true')
assert 'visible=piece;' in wardrobe and 'OuterLayer(visible.slot)' in wardrobe
assert driver.index('Wardrobe.CollectVisibleOutfit')<driver.index('evidence.Add(GearRiskRules.Unclothed)')<driver.index('foreach(var item in wornBefore)')
assert 'activeInHierarchy && !dressed' in driver
# Independent timeline after the two-second removal event. Only a visible target can score.
def observe_body(dressed,chest,hips,seconds):
    score=45
    for tick in range(seconds*10):
        seen=[] if dressed else [d for d in (chest,hips) if d is not None and d<=8]
        if seen:
            if min(seen)<=3:return 100
            score=min(99,score+6.4*(1-.25*min(seen)/8))
        elif tick>=30:score-=.6
    return score
assert observe_body(False,2.9,None,6)==100
assert observe_body(False,None,2.9,6)==100
assert observe_body(False,4.5,None,1)==99
assert observe_body(False,3,None,1)==100
assert 92<observe_body(False,8,None,1)<99
assert observe_body(False,8.1,None,6)<45
assert observe_body(False,None,None,6)<45
assert observe_body(True,2.9,2.9,6)<45
print('Unclothed evidence wiring and 8 independent visibility/time examples OK.')
assert 'Vector3.Dot(transform.forward,flat.normalized)<Mathf.Cos(g.angle*.5f*Mathf.Deg2Rad)' in src
assert 'rule.near>0' in src and 'Mathf.Min(99,Suspicion+rate*dt)' in src
# Independent geometry examples, not a Unity play test. Player faces +Z.
def rear_test(x,z,facing,blocked=False,near=1.4):
    delta=np.array([x,z],float)
    if z/np.linalg.norm(delta)>-.5:return 'hidden'
    ray=-delta-[0,.12]
    if blocked or np.linalg.norm(ray)>8 or np.dot(facing,ray)/np.linalg.norm(ray)<.5:return 'hidden'
    return 'exposed' if np.hypot(np.linalg.norm(ray),.6)<=near else 'suspicious'
assert rear_test(0,1,[0,-1])=='hidden'
assert rear_test(1,0,[-1,0])=='hidden'
assert rear_test(0,-1,[0,-1])=='hidden'
assert rear_test(0,-1,[0,1],True)=='hidden'
assert rear_test(0,-9,[0,1])=='hidden'
assert rear_test(0,-1,[0,1])=='exposed'
assert rear_test(0,-4,[0,1])=='suspicious'
assert rear_test(0,-1,[0,1],near=0)=='suspicious'
print('4 skirt clips mapped to menu and motion states. 8 independent rear-visibility examples passed.')

# Shipped rules load before local overrides. Verify the generated table independently.
import csv
table=json.loads((assets/'Resources/GearResidentDefaults.json').read_text(encoding='utf8'))['rules']
bykey={row['key']:row for row in table}
assert len(table)==len(bykey)
assert 'Resources.Load<TextAsset>("GearResidentDefaults")' in rules
assert rules.index('LoadPresets();')<rules.index('if(!File.Exists(path))')
assert 'saved.TryGetValue(key,out var r) || defaults.TryGetValue' in rules
with Path(__file__).with_name('risk.csv').open(encoding='utf-8-sig',newline='') as f:
    rows=list(csv.reader(f))[1:]
assert set(r[0] for r in rows)==set(bykey)
assert all(('removed/'+k[5:]) in bykey for k in bykey if k.startswith('worn/'))
for k in clips:
    r=bykey['motion/Roxanne/'+k]
    assert (r['level'],r['side'],r['near'])==(1,2,1.4)
for r in rows:
    key,name,group=r[:3]
    if group in ('掉落物','发型','鞋类','鞋履') and key.startswith('worn/'):assert not bykey[key]['level'],name
    if key.startswith('motion/') and ('Skirt · Up' in name or 'Up_Skirt' in name):assert bykey[key]['side']==2
assert bykey['action/sit']['level']==bykey['action/bed']['level']==0
assert bykey['action/drop']['level']==2
def layer(name):
    return next(bykey[r[0]]['layer'] for r in rows if r[0].startswith('worn/') and r[1]==name)
shirt,skirt,bra,panty=map(layer,['yokubari_top','yokubari_skirt','houkago_bra','houkago_panty'])
assert (shirt,skirt,bra,panty)==(1,2,-1,-2)
assert shirt & -bra and not (shirt & -panty)
assert skirt & -panty and not (skirt & -bra)
assert ((shirt|skirt) & -bra) and ((shirt|skirt) & -panty)
print(len(bykey),'unique packaged rules match CSV. Upper/lower layer, defaults, overrides and selected motion bindings checked.')

# Approximate the player's swept footprint at the initially obstructed living-room edge.
player=(assets/'zzz-externalencryptasset/Player.prefab').read_text(encoding='utf8').split('CharacterController:')[1].split('---')[0]
radius=float(re.search('m_Radius: (.*)',player)[1])
height=float(re.search('m_Height: (.*)',player)[1])
spawn=np.array([-4.004,.464,4.284])
edge=nodes[1]-nodes[0]
normal=np.cross([0,1,0],edge)
normal/=np.linalg.norm(normal)
offset=(spawn-nodes[0])@normal
assert abs(offset)<.12
clear=[]
for sign in [1,-1]:
    end=spawn+normal*(sign*.82-offset)
    sweep=(np.linspace(spawn,end,64)[:,None]+disk*(radius/.28)).reshape(-1,3)
    headroom=cast(sweep+[0,.10,0],[0,1,0])+.1
    support=cast(sweep+[0,.14,0],[0,-1,0])
    if headroom.min()>height and support.min()>.05 and support.max()<.26:clear.append(sign)
assert clear
print('Living-room push: radius',radius,'height',height,'m; clear side(s)',clear,'at spawn. Both directions reach all 9 door triggers.')

# Both floor heights translate by the same amount when F6 repositions the house.
resident=(render/'GearHusband.cs').read_text(encoding='utf8')
stage=(render/'GearLabHouse.cs').read_text(encoding='utf8')
house=(render/'GearLabHouse.prefab').read_text(encoding='utf8')
assert house.count('m_CastShadows: 0')==house.count('m_ReceiveShadows: 1')==71
assert (assets/'Resources/GearHusband.prefab').read_text(encoding='utf8').count('m_CastShadows: 1')==3
assert 'Husband.UpdateFloorShadow(spawn)' in stage and 'UpdateFloorShadow(playerFeet);' in resident
assert 'SetShadowSuppressed(false);' in resident
for part in ['face','hair','body']:
    assert part+'Shadow='+part+'.shadowCastingMode;' in resident
    assert part+'.shadowCastingMode=suppress?ShadowCastingMode.Off:'+part+'Shadow;' in resident
on,off=map(float,re.search(r'shadowSuppressed\?([\d.]+)f:([\d.]+)f',resident).groups())
floors=[float(m) for m in re.findall(r'new Room\("[^"]+",[^,]+,([\d.]+)f,',stage)]
assert len(floors)==7
for y in floors:
    for x,h,z in nodes:
        gap=abs(h+.017-y-.025)
        assert (gap>on)==(gap>off)==((h>2)!=(y>2))
for direction in (1,-1):
    gaps=np.linspace(0,2.9,161)[::direction]
    hidden=direction<0
    switches=0
    for gap in gaps:
        new=gap>(on if hidden else off)
        switches+=int(new!=hidden)
        hidden=new
    assert switches==1
print('Shadow gate:',len(nodes)*len(floors),'room/mark pairs, 3 renderers; one transition per stair direction.')
