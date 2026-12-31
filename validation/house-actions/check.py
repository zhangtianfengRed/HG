"""Static wiring, catalog, spring and layout probes. No Unity or C# compiler."""
from pathlib import Path
import sys,math,yaml,base64,csv,hashlib
import tree_sitter as ts,tree_sitter_c_sharp as cs
from PIL import Image,ImageFont
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'gear-prefabs'))
from wardrobe import *
code=A/'Restored'
def text(p):return p.read_text(encoding='utf-8-sig')
parser=ts.Parser(ts.Language(cs.language()))
managed=list(code.glob('GearLab*.cs'))+list(code.glob('SourceWardrobe*.cs'))+list(G.glob('Gear*.cs'))+[code/'PlayerLocomotion.cs',code/'GearActionMenu.cs']
for p in managed:
    assert not parser.parse(p.read_bytes()).root_node.has_error,p
    assert len(guid(p))==32
lab=text(code/'GearLab.cs');driver=text(code/'PlayerLocomotion.cs')
actions=text(code/'GearLabActions.cs')
menu=text(code/'GearActionMenu.cs')
assert 'static readonly bool ShowLegacyPages=false;' in lab
assert 'if(!ShowLegacyPages && index!=ManakaTab)return;' in lab
assert re.search(r'if\(ShowLegacyPages\)\s*\{\s*int next=GUILayout.SelectionGrid',lab)
assert 'GUILayout.Label(tabs[ManakaTab]' in lab
assert re.findall(r'"([^"]+)"',lab.split('string[] tabs={')[1].split('};')[0])[int(re.search(r'ManakaTab=(\d+)',lab)[1])]=='本体适配'
assert 'SelectPage(ManakaTab);' in lab.split('public void ResetLab()')[1].split('public void Equip')[0]
assert 'if(avatar!=null && !PreviewPage)SelectPage(ManakaTab);' in lab
assert 'SelectPage(3)' not in lab and 'KeyCode.I))visible=true;' in lab
assert 'CloseStage();tab=-1;' in lab and '重新载入本体适配' in lab
localCloset=text(code/'SourceWardrobeLocal.cs')
assert 'SelectPage(MissionsTab)' not in actions and 'missions.PlayMissionAction(e,' in actions
assert 'adapted.BindMissionActions(actionMenu.entries,e=>Perform(e))' in actions
assert 'e.group==4 && e.source=="Missions" && !e.expression' in localCloset
assert 'perform(row.mission)' in localCloset and 'owner.hairFolder=="Missions"' in localCloset
assert 'GearLab.ActionAvailable' not in menu
print('Local wardrobe only. Startup, reset, re-enable, I, retry and action routing OK.')
assert 'DefaultExecutionOrder(250)' in lab and lab.index('missions.FollowPlayer')<lab.index('Wardrobe.SyncActor()')
assert 'Inspection.ViewYaw+180f' in driver and '!studio && Input.GetKeyDown(KeyCode.E)' in driver
assert 'if(EditingGearSearch || (studio && Inspection.BlockControls))' in driver
assert 'player.Warp(returnPoint,returnFacing)' in actions and 'studioGround.enabled=groundEnabled' in actions
assert 'performance.Destroy()' in actions and 'performer.fireEvents=oldEvents' in actions
assert 'm_BlendParameter: Speed' in text(A/'AnimatorController/Player.controller')
player=text(A/'zzz-externalencryptasset/Player.prefab')
assert guid(code/'Decrypted/PlayerAnimationParameter.cs') in player
assert 'm_Layer: 6\n  m_Name: Player' in player
for id in ('114132704615343179','114735691894049987'):
    b=player.split('&'+id+'\n')[1].split('--- ')[0]
    assert all(k in b for k in [guid(code/'Decrypted/DynamicBone.cs'),'m_Enabled: 1','m_BlendWeight: 1','m_Damping: 0.085','m_Inert: 0'])
for s in ('HypnoWorker','Roxanne'):
    drives={j.get('drive') for j in read(S/s/'Native/rig.json')['joints']}
    assert {'Breast_L','Breast_R','Breast_L.001','Breast_R.001'}<=drives
for fps in (24,30,60,120,240):
    x=v=peak=0
    for frame in range(2*fps):
        goal=.85 if frame<fps//3 else 0
        steps=math.ceil(100/fps)
        h=1/(fps*steps)
        for _ in range(steps):
            v+=(300*(goal-x)-19*v)*h
            x=max(-1,min(1,x+v*h))
            peak=max(abs(x),peak)
    assert .8<peak<=1 and abs(x)<1e-5
print('C# syntax',len(managed),'scripts. Input routing, DynamicBone drivers, walking blend tree, bounded spring at 24-240 Hz OK.')
pref=R/'GearActionMenu.prefab'
docs={}
for t in text(pref).split('--- !u!')[1:]:
    first,body=t.split('\n',1);n=int(first.split('&')[1])
    assert n not in docs;docs[n]=yaml.load(body,Loader=yaml.CSafeLoader)
for ref in re.findall(r'\{fileID: (\d+)\}',text(pref)):
    assert int(ref)==0 or int(ref) in docs,ref
def get(id):return next(iter(docs[id].values()))
def val(ref):return ref['fileID']
ui=get(100004)
assert ui['m_Script']['guid']==guid(code/'GearActionMenu.cs')
assert len(ui['tiles'])==12 and len(ui['tabs'])==6
assert get(val(ui['panel']))['m_IsActive']==0
assert get(100010)['m_Name']=='Context' and get(100010)['m_IsActive']==0
assert get(val(ui['hint']))['m_Text']=='按 F 互动'
assert 'bar.SetActive(show)' in menu and '!Open && !string.IsNullOrEmpty(message)' in menu
assert '靠近座椅或床' not in menu+actions and 'else actionMenu.Prompt(null,null);' in actions
assert 'if(Open){Prompt(null,null);Show(section);}' in menu
assert 'if(player.Locomotion.EditingGearSearch)actionMenu.Prompt(null,null);' in actions
assert 'if(usingSpot)StopAction();' in actions and 'residentText.transform.parent.gameObject.SetActive(true)' in menu
assert all(get(n)['m_Layer']==5 for n,d in docs.items() if 'GameObject' in d)
assert text(pref).count('GameObject:\n')==99
assert get(100003)['m_ReferenceResolution']=={'x':1440,'y':810}
art={guid(p):p for p in (G/'ActionIcons').glob('*.png')}
by_id={guid(p):p for p in (A/'Sprite').glob('*.asset')}
for p in art.values():
    im=Image.open(p);assert im.mode=='RGBA' and im.size==(192,192)
    l,t,r,b=im.getbbox();assert min(l,t,192-r,192-b)>0,(p,im.getbbox())
img={}
folder=S/'GearMotion'
import struct
data=(folder/'MenuFaces.bytes').read_bytes()
catalogs={}
for src in ['HypnoWorker','Roxanne','LoveHotel','NTRMaster','LoveRoom']:
    doc=read(S/src/'catalog.json')
    catalogs[src]={c['id']:c for c in doc['animations']+doc.get('local',[]) if not c.get('hidden')}
extra=read(R/'MissionsPlus/Clips.json')['clips']
lib=[e for e in ui['entries'] if e['group']==4]
assert {(e['source'],e['id']) for e in lib if e['source']!='Missions'}=={(s,id) for s,c in catalogs.items() for id in c}
assert {e['id'] for e in lib if e['key'].startswith('extra-')}=={x['slot'] for x in extra if x['category']!='其他角色动作'}
presets={e['id'] for e in lib if e['expression'] and e['source']=='LoveRoom' and e['faceAt']>=0}
assert all(e['suggestion'] in presets and e['faceAt']<0 and not e['expression'] for e in lib if e['suggestion'])
print('Optional action cue matches:',sum(bool(e['suggestion']) for e in lib))
assert len(lib)==1996 and sum(e['expression'] for e in lib)==183
assert sum(e['faceAt']>=0 and not e['expression'] for e in lib)==282
assert all(e['expression'] or e['linked'] or e['source']=='Missions' or (S/e['source']/e['file']).is_file() for e in lib)
playerChannels=set(re.findall(r'    - name: (.*)',text(A/'zzz-externalencryptasset/trial/selestia/Body.001.asset')))
for offset in {e['faceAt'] for e in lib if e['faceAt']>=0}:
    def size():
        global offset
        n=struct.unpack_from('<i',data,offset)[0];offset+=4
        assert n>0
        return n
    names=set()
    for _ in range(size()):
        n=size();names.add(data[offset:offset+n].decode());offset+=n
        n=size();offset+=4*n;assert offset<=len(data)
    assert playerChannels.intersection(names)
print(len(playerChannels),'base face channels. Every nonempty track has at least one match.')
missions=[e for e in lib if e['source']=='Missions' and not e['expression']]
assert len(missions)==200 and sum(e['key'].startswith('extra-') for e in missions)==184
assert len({e['id'] for e in missions})==200
for section in (3,4,5):
    groups=Counter((e['source'],e['category']) for e in lib if section==4 or e['expression' if section==5 else 'intimate'])
    for count in [sum(groups.values()),*groups.values()]:
        limit=max(0,((count+3)//4-2)*164)
        visible=set()
        for y in [*range(0,limit,72),limit]:
            first=int(y/164);start=first*4+(4 if y%164>82 else 0)
            visible.update(range(start,min(count,start+8)))
        assert len(visible)==count
assert 'DrawPage' not in text(code/'GearActionMenu.cs')
assert 'performance.Evaluate(0)' in actions and 'loco.CurrentMoveSpeed' in actions
assert '3312d7739989d2b4e91e6319e9a96d76' in text(pref)
assert len([e for e in ui['entries'] if e['group']==-2])==4
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',20)
for e in lib:assert font.getlength(e['title'])<194,e['title']
print(len(lib),'reachable, 183 expressions, 200 Missions actions on local preview. Binary offsets OK.')
for entry in ui['entries']:
    k=entry['icon']['guid']
    if k in art:img[k]=art[k]
    else:
        sp=by_id[k];texture=A/'Texture2D'/(sp.stem+'.png')
        assert guid(texture) in text(sp)
        img[k]=texture
    assert re.search('[一-龥]',entry['title']) and img[k].exists()
    if entry['group']==4 or not entry['source']:continue
    s=entry['source'];catalog=read(S/s/'catalog.json')
    row=next(x for x in catalog['animations'] if x['file']==entry['file'] and x['path']==entry['path'])
    assert not row.get('hidden') and row['duration']>0
    assert row['id'] in {q['id'] for q in read(S/'GearMotion'/(s+'.json'))['states']}
    assert (S/s/row['file']).is_file()
assert len({e['key'] for e in ui['entries']})==len(ui['entries'])==2034
assert {x['key'] for x in ui['entries'] if x['group']==-1}=={'sit','bed'}
for e in ui['entries']:
    if e['key'].startswith('wear-'):assert '"'+e['key'][5:]+'"' in text(code/'MissionsPreview.cs')
for label in ['Towel_Open','Jacket_Open']:
    c=read(S/'Roxanne/catalog.json')['items']
    assert any(x['key']==next(t['key'] for t in c if t['name']==label) for x in read(S/'Roxanne/Appearance/states.json')['pairs'])
print('99 UI objects. 6 groups, 12 recycled slots, 34 contextual definitions,',len(art),'original vector icons. Motion IDs and sprites OK.')
def xy(obj):return obj['x'],obj['y']
def rect(n):
    tr=get(n+1)
    x,y=xy(tr['m_AnchoredPosition'])
    w,h=xy(tr['m_SizeDelta'])
    if n==100000:return 720,405,1440,810
    px,py,pw,ph=rect(val(tr['m_Father'])-1)
    if tr['m_AnchorMin']!=tr['m_AnchorMax']:return px,py,pw,ph
    return px+x,py-y,w,h
def hexrgb(col):return '#'+''.join('%02x'%round(col[k]*255) for k in 'rgb')
def preview(tab):
    # Render serialized rects and the actual sprites. This is an offline layout check.
    content=[e for e in ui['entries'] if e['group']==tab]
    if tab==2:content=[e for e in content if e['key']=='outer' or e['source']=='Roxanne']
    svg=['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1000" height="710" viewBox="220 50 1000 710">']
    svg+=['<rect x="220" y="50" width="1000" height="710" fill="#222b43"/>']
    overrides={}
    if tab>=3:
        content=[e for e in lib if tab==4 or (tab==3 and e['intimate']) or (tab==5 and e['expression'] and e['source']=='LoveRoom')]
        if tab==5:content+=[e for e in lib if e['expression'] and e['source']!='LoveRoom']
    overrides[val(ui['sourceLabel'])]='全部来源' if tab>=3 else '快捷动作'
    overrides[val(ui['categoryLabel'])]='全部分类' if tab>=3 else ''
    if len(content)>8:overrides[val(ui['subtitle'])]=f'本组 {len(content)} 项    滚轮或拖动浏览    1–8 播放'
    for i,t in enumerate(ui['tiles']):
        if i>=len(content):continue
        if tab>=3:overrides[val(t['context'])]=content[i]['source']+' · '+content[i]['category']
        overrides[val(t['icon'])]=content[i]['icon']
        overrides[val(t['title'])]=content[i]['title']
    for id,doc in docs.items():
        if 'GameObject' not in doc or id<=val(ui['panel']):continue
        if val(ui['tiles'][min(8,len(content))]['plate'])-3<=id<val(ui['subtitle'])-3:continue
        if tab<3 and val(ui['arrows'][0])-3<=id<val(ui['viewport'])-3 and id+3!=val(ui['sourceLabel']):continue
        if id+3==val(ui['viewport']) or (len(content)<=8 and id+3 in (val(ui['track']),val(ui['thumb']))):continue
        n=id+3;c=get(n)
        x,y,w,h=rect(id)
        assert x-w/2>=248 and x+w/2<=1192 and y-h/2>=78 and y+h/2<=732,(x,y,w,h)
        color=hexrgb(c['m_Color'])
        if 'm_Text' in c:
            title=str(overrides.get(n,c['m_Text']));size=c['m_FontData']['m_FontSize']
            font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',size)
            if c['m_FontData']['m_BestFit']:
                while size>12 and font.getlength(title)>=w:
                    size-=1;font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',size)
            assert font.getlength(title)<w,(title,w,font.getlength(title))
            left=c['m_FontData']['m_Alignment']==3
            svg.append(f'<text x="{x-w/2 if left else x}" y="{y+size*.34}" fill="{color}" font-family="Microsoft YaHei" font-size="{size}" text-anchor="{"start" if left else "middle"}">{title}</text>')
        else:
            if val(ui['tabs'][tab])==n:color='#266f71'
            sprite=overrides.get(n,c['m_Sprite']).get('guid')
            if n==val(ui["thumb"]):y-=124
            if not sprite or sprite==guid(A/'Sprite/Semi Rounded.asset'):
                svg.append(f'<rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" rx="{min(12,w/2)}" fill="{color}"/>')
            else:
                if n in overrides:color='#ffcca0' if tab in (2,3) else '#79e2d5'
                file=img[sprite] if sprite in img else A/'Texture2D'/(by_id[sprite].stem+'.png')
                data=base64.b64encode(file.read_bytes()).decode()
                svg.append(f'<mask id="g{n}"><image x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" xlink:href="data:image/png;base64,{data}"/></mask><rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" mask="url(#g{n})" fill="{color}"/>')
    write(here/('panel-'+str(tab)+'.svg'),'\n'.join(svg+['</svg>']))
for j in range(6):preview(j)
print('Screen-space layout and Chinese label widths OK. No Unity launch.')
collect()
drape=Counter(x['fabric'] for x in recipes.values() if x.get('fabric'))
print('Drape candidates before fit/height filters',dict(drape))
assert all(not x['floor'] and not x.get('tracks') and not x.get('controls') for x in recipes.values() if x.get('fabric'))
assert len(drape)==4
with (here/'manifest.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f)
    writer.writerow(['path','sha256'])
    for p in sorted([*managed,pref,folder/'MenuFaces.bytes',*(G/'InteriorMeshes').glob('*.asset'),*(G/'DoorMeshes').glob('*.asset'),G/'GearLabInteriorPaint.png',G/'GearLabHouse.prefab',*art.values()]):
        for file in (p,Path(str(p)+'.meta')):
            writer.writerow([file.relative_to(A).as_posix(),hashlib.sha256(file.read_bytes()).hexdigest()])
