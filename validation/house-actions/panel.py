"""Generate the permanent screen-space action prefab, including every child and sprite reference."""
from pathlib import Path
import sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'gear-prefabs'))
from wardrobe import *
icons=G/'ActionIcons'
write(Path(str(icons)+'.meta'),f'fileFormatVersion: 2\nguid: {uid(icons)}\nfolderAsset: yes\nDefaultImporter:\n  externalObjects: {{}}\n')
for p in icons.glob('*.png'):
    write(Path(str(p)+'.meta'),f'''fileFormatVersion: 2
guid: {uid(p)}
TextureImporter:
  externalObjects: {{}}
  serializedVersion: 13
  mipmaps:
    enableMipMap: 0
    sRGBTexture: 1
  isReadable: 0
  maxTextureSize: 256
  textureSettings:
    serializedVersion: 2
    filterMode: 1
    wrapU: 1
    wrapV: 1
  nPOTScale: 0
  spriteMode: 1
  spriteMeshType: 0
  alignment: 0
  spritePivot: {{x: 0.5, y: 0.5}}
  spritePixelsToUnits: 100
  alphaUsage: 1
  alphaIsTransparency: 1
  textureType: 8
  spriteSheet:
    serializedVersion: 2
    sprites: []
    spriteID: {uid(p)}
    internalID: 0
''')
def sprite(name):
    if not name:return '{fileID: 0}'
    p=icons/(name+'.png')
    if p.exists():return ref(p,21300000,3)
    p=A/'Sprite'/(name+'.asset')
    assert p.exists(),p
    return ref(p,21300000)
def color(value):
    v=bytes.fromhex(value) if len(value)==8 else bytes.fromhex(value+'ff')
    return '{'+', '.join(k+': '+str(round(x/255,5)) for k,x in zip('rgba',v))+'}'
def fid(n):return '{fileID: '+str(n)+'}'
def mono(n,go,script):
    return obj(114,n,'MonoBehaviour',go)+f'''  m_Enabled: 1
  m_EditorHideFlags: 0
  m_Script: {{fileID: 11500000, guid: {script}, type: 3}}
  m_Name:
  m_EditorClassIdentifier:
'''
nodes={}
def element(parent,name,x,y,w,h,asset=None,fill='ffffff',label=None,size=22,bold=False,anchor=(.5,.5),left=False):
    n=100000+len(nodes)*10
    if parent:nodes[parent][0].append(n)
    s=''
    if parent:
        text=label is not None
        s=obj(222,n+2,'CanvasRenderer',n)+'  m_CullTransparentMesh: 1\n'
        s+=mono(n+3,n,'5f7201a12d95ffc409449d95f23cf332' if text else 'fe87c0e1cc204ed48ad3b37840f39efc')
        s+=f'''  m_Material: {{fileID: 0}}
  m_Color: {color(fill)}
  m_RaycastTarget: 0
  m_Maskable: 1
  m_OnCullStateChanged:
    m_PersistentCalls:
      m_Calls: []
'''
        if text:
            s+=f'''  m_FontData:
    m_Font: {{fileID: 0}}
    m_FontSize: {size}
    m_FontStyle: {int(bold)}
    m_BestFit: {int(name=="Context")}
    m_MinSize: 12
    m_MaxSize: {size}
    m_Alignment: {3 if left else 4}
    m_AlignByGeometry: 0
    m_RichText: 0
    m_HorizontalOverflow: 0
    m_VerticalOverflow: 0
    m_LineSpacing: 1
  m_Text: {json.dumps(label,ensure_ascii=False)}
'''
        else:
            s+=f'''  m_Sprite: {sprite(asset)}
  m_Type: {1 if asset=='Semi Rounded' else 0}
  m_PreserveAspect: {int(bool(asset) and asset!='Semi Rounded')}
  m_FillCenter: 1
  m_FillAmount: 1
  m_PixelsPerUnitMultiplier: 2.5
'''
    nodes[n]=([],name,parent,x,y,w,h,anchor,s)
    return n
root=element(0,'GearActionMenu',0,0,0,0)
hud=element(root,'Context',132,51,514,62,'Semi Rounded','0e1a2cf4',anchor=(.5,0))
near=element(hud,'Interaction',-214,0,34,34,'sit','79e2d5')
hint=element(hud,'Hint',24,0,445,50,label='按 F 互动',size=21)
shade=element(root,'Modal',0,0,0,0,fill='070f2078',anchor=None)
panel=element(shade,'Actions',0,0,944,654,'Semi Rounded','101d30fc')
element(panel,'Accent',-430,270,6,34,fill='79e2d5')
element(panel,'Title',-302,270,215,56,label='动作选择',size=34,bold=True,left=True)
element(panel,'Key',-154,270,53,38,'Semi Rounded','25485c')
element(panel,'Key label',-154,270,50,40,label='E',size=22,bold=True,fill='90eddf')
close=element(panel,'Dismiss',411,270,44,44,'Close (Popup)')
tabs=[]
for j,title in enumerate(['日常','交流','穿搭','情趣','全部动作','表情']):
    n=element(panel,'Group '+str(j),-360+j*144,203,134,50,'Semi Rounded','202e41')
    tabs.append(n+3)
    element(n,'Label',0,0,130,48,label=title,bold=True,size=23)
arrows=[]
labels=[]
for center,width,title in [(-225,352,'来源'),(210,384,'分类')]:
    for sign in (-1,1):
        n=element(panel,title+str(sign),center+sign*(width/2-24),139,48,42,'Semi Rounded','202e41')
        arrows.append(n+3)
        element(n,'Direction',0,1,44,40,label='〈' if sign<0 else '〉',size=19,fill='79e2d5')
    labels.append(element(panel,title,center,139,width-100,43,label=title,size=21)+3)
view=element(panel,'Viewport',-10,-55,840,328,fill='00000000')
track=element(panel,'Scroll track',429,-55,18,328,'Semi Rounded','202e41')
thumb=element(track,'Handle',0,0,10,80,'Semi Rounded','79e2d5')
tiles=[]
for i in range(12):
    n=element(view,'Slot '+str(i+1),-315+(i%4)*210,82-(i//4)*164,198,152,'Semi Rounded','202e41')
    shortcut=element(n,'Shortcut',-75,53,36,30,label=str(i+1) if i<8 else '',size=16,fill='91acc7')
    context=element(n,'Context',12,53,161,26,label='',size=14,fill='91acc7')
    icon=element(n,'Glyph',0,7,60,60,fill='79e2d5')
    title=element(n,'Name',0,-47,194,43,label='',size=20)
    tiles.append((n+3,icon+3,title+3,shortcut+3,context+3))
sub=element(panel,'Instructions',-161,-265,535,50,label='点击图标或按数字键播放',fill='b4cde4',size=20,left=True)
stop=element(panel,'Stop',293,-264,267,54,'Semi Rounded','202e41')
element(stop,'Label',0,0,260,47,label='停止动作   Space',size=21)
out=head
for n,(children,name,parent,x,y,w,h,anchor,s) in nodes.items():
    t=node(n,name,parent,children,[n+2,n+3] if parent and n!=view else [n+2,n+3,n+4],5,active=int(n not in (shade,hud)))
    t=t.replace('--- !u!4 &','--- !u!224 &').replace('\nTransform:\n  serializedVersion: 2\n','\nRectTransform:\n')
    for k,xy in [('AnchorMin',anchor or (0,0)),('AnchorMax',anchor or (1,1)),('AnchoredPosition',(x,y)),('SizeDelta',(w,h)),('Pivot',(.5,.5))]:
        t+=f'  m_{k}: {{x: {xy[0]}, y: {xy[1]}}}\n'
    out+=t+s
    if n==view:out+=mono(n+4,n,'3312d7739989d2b4e91e6319e9a96d76')+'  m_Padding: {x: 0, y: 0, z: 0, w: 0}\n  m_Softness: {x: 0, y: 0}\n'
out+=obj(223,root+2,'Canvas',root)+'''  m_Enabled: 1
  serializedVersion: 3
  m_RenderMode: 0
  m_Camera: {fileID: 0}
  m_PlaneDistance: 100
  m_PixelPerfect: 0
  m_ReceivesEvents: 1
  m_OverrideSorting: 1
  m_SortingLayerID: 0
  m_SortingOrder: 80
  m_TargetDisplay: 0
'''
out+=mono(root+3,root,'0cd44c1031e13a943bb63640046fad76')+'''  m_UiScaleMode: 1
  m_ReferencePixelsPerUnit: 100
  m_ScaleFactor: 1
  m_ReferenceResolution: {x: 1440, y: 810}
  m_ScreenMatchMode: 1
  m_MatchWidthOrHeight: 0.5
  m_FallbackScreenDPI: 96
  m_DefaultSpriteDPI: 96
  m_DynamicPixelsPerUnit: 1
'''
out+=mono(root+4,root,guid(A/'Restored/GearActionMenu.cs'))
for prop,id in dict(panel=shade,close=close+3,stop=stop+3,nearIcon=near+3,hint=hint+3,subtitle=sub+3,sourceLabel=labels[0],categoryLabel=labels[1],viewport=view+3,track=track+3,thumb=thumb+3).items():out+=f'  {prop}: {fid(id)}\n'
for prop,id in dict(seatIcon='sit',bedIcon='bed',menuIcon='Play').items():out+=f'  {prop}: {sprite(id)}\n'
out+='  arrows:\n'+''.join('  - '+fid(t)+'\n' for t in arrows)
out+='  tabs:\n'+''.join('  - '+fid(t)+'\n' for t in tabs)+'  tiles:\n'
for bg,icon,title,shortcut,context in tiles:out+=f'  - plate: {fid(bg)}\n    icon: {fid(icon)}\n    title: {fid(title)}\n    shortcut: {fid(shortcut)}\n    context: {fid(context)}\n'
out+='  entries:\n'
clips={s:{a['name']:a for a in read(S/s/'catalog.json')['animations']} for s in ('Roxanne','HypnoWorker','LoveRoom')}
def entry(group,key,title,art,source='',name=None):
    c=clips[source][name or key] if source else {}
    if source:assert (S/source/c['file']).is_file() and c['duration']>0
    global out
    out+=f'''  - key: {key}
    title: {title}
    group: {group}
    icon: {sprite(art)}
    source: {source}
    file: {c.get("file","")}
    path: {c.get("path","")}
'''
for j,group in enumerate([
 [('stretch','伸个懒腰','stretch'),('sleepy','打个哈欠','Z Sleeping'),('waiting','稍等片刻','Clock Basic'),('hot','扇风降温','warm'),('sneeze','打喷嚏','breathe'),('laugh','开怀大笑','Smile (Basic)'),('surprised','吓了一跳','surprise'),('shush','嘘，轻一点','hush')],
 [('wave','挥手问好','wave'),('bow','鞠躬致意','bow'),('thumbsup','竖起拇指','thumb'),('scold','认真批评','Fire'),('talk-normal_Loop','轻松聊天','Chat (Points)'),('talk-shy_Loop','害羞交谈','Heart'),('talk-explain_Loop','比划讲解','User - Chat'),('surprised2','惊讶回应','Light Bulb - On')]]):
    for key,title,art in group:entry(j,'Gesture_'+key,title,art,'HypnoWorker')
for k,title,icon in [('coat','解开外套','jacket'),('sleeve','松开衣袖','function_icon_custume_top'),('close','整理外套','Body'),('pick','拾起外套','Arrow Up')]:entry(2,k,title,icon)
for k,title,icon in [('Shirt','衬衫','function_icon_custume_top'),('Skirt','裙子','skirt'),('Socks','袜子','socks'),('Shoes','鞋子','function_icon_custume_boots'),('Jacket','外套','jacket'),('Bra','内衣','camisole'),('Panty','内裤','briefs')]:entry(2,'wear-'+k,title,icon)
for k,title,icon in [('Jack_Open','敞开夹克','jacket'),('Jack_End','合上夹克','jacket'),('Towel_Open','松开浴巾','towel'),('Towel_Close','裹好浴巾','towel')]:entry(2,k,title,icon,'Roxanne')
entry(2,'outer','收起外衣','function_icon_custume_top','Roxanne','FlauntCoat')
entry(-1,'sit','坐下休息','sit','Roxanne','SitStoolLoop')
entry(-1,'bed','躺下休息','bed','LoveRoom','Sleeping Girl')
for key,title in zip(('Walk','Run','Crouch_Walk','Crouch_Idle'),('行走','奔跑','蹲行','蹲伏')):
    entry(-2,'step-'+key,title,'Body','Roxanne','WalkFwdSexy_KD_Fix' if key=='Walk' else key)
from library import library
out+=library(sprite)
save(R/'GearActionMenu.prefab',out)
print('Canvas',len(nodes),'objects;',len(tiles),'slots')
