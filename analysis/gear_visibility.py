from pathlib import Path
import re,json
root=Path('recreation/Recovered/Assets')
b=(root/'zzz-externalencryptasset/Player.prefab').read_text()
objs=dict(re.findall(r'^--- !u!\d+ &(\d+)\n(.*?)(?=^---|\Z)',b,re.S|re.M))

def refs(t):return re.findall(r'- {fileID: (\d+)}',t)
def scan(go):
 for j in re.findall(r'component: {fileID: (\d+)',objs[go]):
  m=objs[j]
  if m.startswith('Transform:'):
   for child in refs(m.split('  m_Children:')[1].split('  m_Father:')[0]):
    yield from scan(re.search(r'm_GameObject: {fileID: (\d+)',objs[child])[1])
  if m.startswith(('SkinnedMeshRenderer:','MeshRenderer:')):
   geo=m if m.startswith('Skinned') else ''.join(objs[k] for k in re.findall(r'component: {fileID: (\d+)',objs[go]) if objs[k].startswith('MeshFilter:'))
   yield [bool(re.search(r'^  m_Mesh: {fileID: (?!0})\d+',geo,re.M)),bool(re.search(r'm_Materials:\n  - {fileID: [1-9]',m)), '  m_Enabled: 1' in m]
groups=refs(b.split('  CosplayControllers:')[1].split('  OtherCosplat')[0])[:21]
out=[]
for i,x in enumerate(groups):
 ids=refs(objs[x].split('  parts:')[1])
 parts=[dict(name=re.search('m_Name: (.*)',objs[id])[1],renderers=list(scan(id))) for id in ids]
 rows=[r for p in parts for r in p['renderers']]
 label=next(f.stem for f in (root/'MonoBehaviour').glob('RCosplay*.asset') if 'Part' not in f.name and f'  Type: {i}\n' in f.read_text())
 print(i,label,len(ids),len(rows),sum(r[0] for r in rows),sum(r[1] for r in rows),sum(any(all(r) for r in p['renderers']) for p in parts))
 out.append(dict(group=i,label=label,parts=parts))
Path('evidence/gear-visibility.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
