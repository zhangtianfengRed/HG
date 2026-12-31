from pathlib import Path
import re,uuid,collections,json
a=Path('recreation/Recovered/Assets')
out=a/'Restored/Gear'
out.mkdir(exist_ok=True)
ids=dict(MItem=1796255341,MItemRecord=-1588073422,MClothes=1428564004,MClothesRecord=1643742876,MCostume=413100571,RCostume=-1458671132,MCosplay=-332243755,RCosplay=-294514141,RCosplayParts=-851943886,MRank=689219341,MRankRecord=1663518859,MRankRelease=-652149881,MRankReleaseRecord=562080341)
classes={}
for file in ['gear-fields','gear-more','gear-refs']:
 for line in Path('evidence/'+file+'.txt').read_text(encoding='utf-8-sig').splitlines():
    if not line:continue
    if line.startswith('0x'):
        off,key,typ=line.split()
        if int(off,16)>=24:fields.append((key,typ))
    else:
        fullname=line.split()[1]
        ns,cls=fullname.rsplit('.',1)
        fields=[]
        classes[cls]=(ns,fields)
arrays={'MItem':'MItemRecord','MClothes':'MClothesRecord','MCostume':'RCostume','MCosplay':'RCosplay','RCosplay':'RCosplayParts','MRank':'MRankRecord','MRankRelease':'MRankReleaseRecord','MClothesRecord':'ClothingAction'}
keys={'MClothes':'ClothesType','MRank':'Rank'}
refs={}
for cls,num in ids.items():
    ns,fields=classes[cls]
    guid=uuid.uuid5(uuid.NAMESPACE_URL,'secret-flasher-manaka/gear/'+cls).hex
    refs[str(num)]=(cls,guid)
    lines=['using UnityEngine;', 'namespace '+ns+' {']
    if cls=='MClothesRecord':
        lines+=['[System.Serializable] public class ClothingAction {','    public string NameKey;','    public int Rp,State;','    public float FrontStrangeness,SideStrangeness,BackStrangeness;','    public bool IsArmActionFromPrev,IsArmActionFromNext;','}']
    lines+=['public sealed class '+cls+' : ScriptableObject {']
    for name,t in fields:
        if name in ['<GetReinforceSettings>k__BackingField','<TypeId>k__BackingField']:continue
        typename={'System.String':'string','System.Single':'float','System.Boolean':'bool'}.get(t,'int')
        if t=='?':typename='int[]' if 'ShrinkTypes' in name else arrays[cls]+'[]'
        if name.startswith('<'):lines+=['    [field: SerializeField] public '+typename+' '+name[1:name.index('>')]+' {get; private set;}']
        else:lines+=['    public '+typename+' '+name+';']
    if cls.startswith('M') and cls in arrays:
        key=keys.get(cls,'State' if cls=='MClothesRecord' else 'Type')
        lines+=['    public '+arrays[cls]+' Get(int id) => System.Array.Find('+fields[-1][0]+', row => row != null && row.'+key+' == id);']
    f=out/(cls+'.cs')
    code='\n'.join(lines+['}','}',''])
    if not f.exists():f.write_text(code)
    elif f.read_text()!=code:raise ValueError(f)
    meta=f.with_suffix('.cs.meta')
    if not meta.exists():meta.write_text('fileFormatVersion: 2\nguid: '+guid+'\n')
    assert guid in meta.read_text()
count=collections.Counter()
for f in (a/'MonoBehaviour').glob('*.asset'):
    if not f.name.startswith(('MItem','MCloth','MCos','RCos','MRank')):continue
    raw=f.read_bytes()
    m=re.search(rb'm_Script: \{fileID: (-?\d+), guid: 06dd3d5416bf43ea368cc39ff96e6d5a',raw)
    if not m or m[1].decode() not in refs:continue
    cls,g=refs[m[1].decode()]
    f.write_bytes(raw.replace(m[0],b'm_Script: {fileID: 11500000, guid: '+g.encode()))
    count[cls]+=1
print(count)
if count:Path('evidence/gear-relinked.json').write_text(json.dumps(count,indent=2))

