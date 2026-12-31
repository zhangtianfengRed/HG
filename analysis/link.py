from pathlib import Path
import csv,re,uuid,json,collections
root=Path('recreation/Recovered/Assets')
refs={}
rows=list(csv.DictReader(open('evidence/unlinked-scenes.csv',encoding='utf-8-sig')))
for name,num in dict(MStage=-1454004055,MStageRecord=266061616,SaveSlotItemView=1820852317,ChooseLanguageView=-751339979,SelectDifficultyPanelView=2006166314,SelectSexOptionPanelView=1727405835,CustomizeCheckItemView=-157724105,ManualSavePanelView=1904632329).items():
    rows.append(dict(scriptID=str(num),assembly='Assembly-CSharp.dll',**{'class':name}))
bundle=json.loads(Path('evidence/decrypted-scripts.json').read_text())
bundle_by_class={v.rsplit('.',1)[-1]:g for g,v in bundle.items()}
for r in rows:
    name=r['class'].split('.')[-1]
    script=root/'Restored'/(name+'.cs')
    if not script.exists():script=root/'Restored'/'Decrypted'/(name+'.cs')
    if not script.exists():continue
    meta=script.with_suffix('.cs.meta')
    if not meta.exists():
        g=bundle_by_class.get(name) or uuid.uuid5(uuid.NAMESPACE_URL,'secret-flasher-manaka/'+name).hex
        meta.write_text('fileFormatVersion: 2\nguid: '+g+'\n')
    guid=re.search('guid: (\\w+)',meta.read_text())[1]
    origin=Path('extracted/Static/ExportedProject/Assets/Plugins')/(r['assembly']+'.meta')
    old=re.search('guid: (\\w+)',origin.read_text())[1]
    refs[(r['scriptID']+', guid: '+old).encode()]=(name,('11500000, guid: '+guid).encode())
counts=collections.Counter()
def replace(m):
    if m[1] not in refs:return m[0]
    n,v=refs[m[1]]
    counts[n]+=1
    return b'm_Script: {fileID: '+v
for f in root.rglob('*'):
    if f.suffix not in ('.unity','.prefab') and not f.match('MStage*.asset'):continue
    b=f.read_bytes()
    out=re.sub(rb'm_Script: \{fileID: (-?\d+, guid: [0-9a-f]{32})',replace,b)
    if b!=out:f.write_bytes(out)
print(counts)
if counts:
    with open('evidence/relinked.jsonl','a') as fp:fp.write(json.dumps(counts)+'\n')
