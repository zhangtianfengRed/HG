"""Build E menu from exposed player rows. Store only numeric face samples, no donor events."""
from wardrobe import *
import struct, json, re, io
from collections import Counter
sources=['HypnoWorker','Roxanne','LoveHotel','NTRMaster','LoveRoom']
rules=[
 ('sleep','睡眠'),('blink','眨眼'),('sospiro','叹气'),('surpris','惊讶'),('cry','哭泣'),('smile','微笑'),
 ('kiss','亲吻'),('massage','按摩'),('chair','椅上'),('sofa','沙发'),('desk|table','桌边'),('lying|lay down','躺下'),
 ('hug','拥抱'),('sitting|sit','坐姿'),('bed','床上'),('standby','准备'),('insert','进入'),('react','回应'),('ownfinish','收尾'),('standing','站姿'),('kneel|knee','跪姿'),
 ('walk','行走'),('crouch','蹲伏'),('run','跑步'),('jump','跳跃'),('swim','游泳'),('climb|ladder','攀爬'),('wave','挥手'),
 ('talk|speak','交谈'),('stretch','伸展'),('bow','鞠躬'),('shy','害羞'),('laugh','大笑'),('pose','摆姿'),
 ('vib|toy|dildo|didlo','道具互动'),('towel','浴巾'),('jack','夹克'),('shirt','衬衣'),('pant','裤装'),('skirt','裙装'),
 ('flustered','慌张'),('nervous','紧张'),('stressed','压力'),('ecstatic','陶醉'),('excited','兴奋'),('neutral','自然'),
 ('pleasure','愉悦'),('orgasm|climax','高潮'),('lotion','乳液'),('bat','球棒'),('idle','待机'),('pick','拾取'),('dance','舞蹈')]
def caption(g,name,n):
    if re.search('[一-龥]',name) and not ' · ' in name:
        return name[:9] if re.match(r'\d{3} ',name) else name[:6]+f' {n:02}'
    name=name.lower()
    part=next((v for k,v in [('brows','眉'),('eye','眼'),('mouth','嘴')] if k in name),'')
    if part and 'pose' in name:
        return part+next((v for k,v in [('angry','生气'),('annoy','不悦'),('embarr','害羞'),('happy','开心'),('relax','放松'),('sad','难过'),('close','闭合')] if k in name),'部姿态')+f' {n:02}'
    base=next((v for k,v in rules if re.search(k,name)),g.replace('体位·','').split(' ')[0])
    phase=next((v for k,v in [('after','余韵'),('finish|end','收尾'),('slow|weak','轻缓'),('fast|strong','加快'),('medium|normal','中速'),('start|open','开始'),('close','合上'),('loop','循环'),('idle','待机')] if re.search(k,name)),'')
    return (base+(phase if phase!=base else ''))[:6]+f' {n:02}'
def library(sprite):
    buf=io.BytesIO();seen={};out=[];counts=Counter();totals=Counter()
    def record(s,k,c,group,face,linked,adult,curves,title=None):
        name=c['name']
        counts[s,group]+=1
        label=title or caption(group,name,counts[s,group])
        if face:
            icon='Smile (Basic)'
            if '爱心' in name or '亲吻' in label:icon='Heart'
            elif re.search('惊讶|吃惊|吓|惊奇',label):icon='Shocked'
            elif re.search('眨眼|单眼|闭眼|眼闭|眯眼',label):icon='function_icon_eye_hide'
            elif '睡' in label:icon='Z Sleeping'
            elif '害羞' in label:icon='Heart - Outline'
            elif '呼吸' in label or '喘' in label:icon='breathe'
            for pattern,key in [('大笑|甜笑|傻笑','grin'),('轻笑|满足','soft'),('开心|眯眼笑','happy'),('半眼|放松','calm'),('猫咪','cat'),('调皮|单眼闭|眨眼','wink'),('害羞','blush'),('难过|哭泣|泪眼|苦笑|紧张','sad'),('生气|不悦|嫌弃','angry'),('嘟嘴|亲吻','pout'),('＞＜|咬牙','blink')]:
                if re.search(pattern,label+name):icon='face-'+key;break
            if s=='LoveRoom' and group=='表情':
                if c['id']=='preset-0':label='恢复动作表情';icon='face-reset'
                elif re.search('[一-龥]',name):label=name
                else:label='紧闭双眼'
        elif re.search('床|躺|睡|卧',label+group):icon='bed'
        elif re.search('椅|坐|沙发',label+group):icon='sit'
        elif re.search('穿|衣|装|浴巾',label+group):icon='jacket'
        elif re.search('手势|挥手',label+group):icon='wave'
        elif adult:icon='Heart' if not re.search('快|加快|高潮',label+group) else 'Fire'
        else:icon='Body' if '姿' in label+group else 'Play'
        path=c.get('facePath')
        token=(s,path or c['id'])
        if token not in seen and (curves or path):
            if path:curves=read(S/s/path)['facial']
            channels={j['name']:j['values'] for j in curves if j.get('values')}
            if channels:
                seen[token]=buf.tell()
                buf.write(struct.pack('<i',len(channels)))
                for key,values in channels.items():
                    data=key.encode()
                    buf.write(struct.pack('<i',len(data))+data+struct.pack('<i',len(values))+struct.pack('<%df'%len(values),*values))
        offset=seen.get(token,-1)
        totals['entries']+=1;totals['face']+=face;totals['intimate']+=adult;totals['bodyWithFace']+=not face and offset>=0
        suggestion=''
        if offset<0 and not face:
            # No invented pairing for numbered variants. Only explicit action cues.
            for pattern,pose in [('sleep',41),('crying|weep',34),('shy|embarrass',14),('laugh',4),('surpris',31),('wavehand|gesture_wave|gesture_bow|talk-normal',1)]:
                if re.search(pattern,name,re.I):suggestion='preset-'+str(pose);break
            if adult and not suggestion:
                for pattern,pose in [('standby',14),('after|recovery',8),('climax|orgasm|finish',25),('strong|fast|体位·快',23),('slow|weak|体位·慢',22)]:
                    if re.search(pattern,name+' '+group,re.I):suggestion='preset-'+str(pose);break
        totals['suggested']+=bool(suggestion)
        fields=dict(suggestion=suggestion,title=label,group=4,source=s,id=c['id'],category=group,intimate=int(adult),linked=int(linked),expression=int(face),
            faceAt=offset,begin=c.get('begin',0),finish=c.get('finish',0),duration=c.get('duration',0),file=c.get('file',''),path=c.get('path',''))
        out.append(f'  - key: {k}\n    icon: {sprite(icon)}\n'+''.join('    '+a+': '+json.dumps(b,ensure_ascii=False)+'\n' for a,b in fields.items()))
    for s in sources:
        doc=read(S/s/'catalog.json')
        for j,c in enumerate(doc['animations']+doc.get('local',[])):
            if c.get('hidden'):continue
            g=c['group'];name=c['name']
            face=bool(c.get('faceOnly') or c.get('face'))
            linked=bool(c.get('part') or c.get('tracks') or name.startswith(('Towel_','Jack_')))
            adult=not face and (g.startswith(('互动','体位')) or g in ('内衣动作','道具互动','亲密互动','抬臀','侧卧','桌边','床上','沙发','背向','墙边','浴室','按摩','补充动作','场景动作') or
                bool(re.search('vibe|dildo|didlo|toy|sex|masturb|kiss|orgasm|vibrator|paizuri|ecchi|fellatio|blowjob|handjob|cowgirl|doggy|hentai|_egg_',name,re.I)))
            curves=c.get('facial',[])
            if c.get('face') and c.get('samples'):curves=curves+[dict(name=c['face'],values=c['samples'])]
            record(s,'lib-'+s+str(j),c,g,face,linked,adult,curves)
    faces={x['id']:x['channels'] for x in read(R/'MissionsPlus/Face.json')['items']}
    for c in read(R/'MissionsPlus/Clips.json')['clips']:
        if c['category']=='其他角色动作':continue
        facial=c['id'] in faces
        record('Missions','extra-'+c['slot'],dict(c,id=c['slot']),c['category'],facial,False,c['category']=='特殊互动',faces.get(c['id'],[]))
    code=(A/'Restored/MissionsPreview.cs').read_text(encoding='utf-8-sig')
    def names(field):return re.findall('"([^"]+)"',code.split('string[] '+field+'={')[1].split('};')[0])
    for i,(name,title) in enumerate(zip(names('extras'),names('titles'))):
        record('Missions','mission-'+str(i),dict(id=name,name=name),'穿搭互动',False,False,False,[],title)
    p=S/'GearMotion/MenuFaces.bytes'
    if not p.exists() or p.read_bytes()!=buf.getvalue():p.write_bytes(buf.getvalue())
    meta=Path(str(p)+'.meta')
    if not meta.exists():write(meta,f'fileFormatVersion: 2\nguid: {uid(p)}\nDefaultImporter:\n  externalObjects: {{}}\n')
    print(totals,len(seen),'face tracks',buf.tell(),'bytes')
    return ''.join(out)
