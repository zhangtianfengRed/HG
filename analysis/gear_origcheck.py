from pathlib import Path
import sys,json,re,collections
sys.path.insert(0,'D:/rev/tools/python-unity')
import UnityPy
env=UnityPy.load('extracted/Decrypted/models.bundle')
root=Path('recreation/Recovered/Assets')
b=(root/'zzz-externalencryptasset/Player.prefab').read_text()
objs=dict(re.findall(r'^--- !u!\d+ &(\d+)\n(.*?)(?=^---|\Z)',b,re.S|re.M))

def refs(t):return re.findall(r'- {fileID: (\d+)}',t)
groups=refs(b.split('  CosplayControllers:')[1].split('  OtherCosplat')[0])[:21]
def transform(g):return re.search(r'component: {fileID: (\d+)',objs[g])[1]
def indices(t):
 p=re.search('m_Father: {fileID: (\\d+)',objs[t])[1]
 if p=='0':return []
 return indices(p)+[refs(objs[p].split('  m_Children:')[1].split('  m_Father:')[0]).index(t)]
player=next(o.read() for o in env.objects if o.type.name=='GameObject' and o.read().m_Name=='Player')
def inspect(t):
 g=t.m_GameObject.read()
 for pair in g.m_Component:
  c=pair.component
  if c.type.name not in ('SkinnedMeshRenderer','MeshRenderer'):continue
  v=c.read()
  mesh=v.m_Mesh if c.type.name=='SkinnedMeshRenderer' else next((z.component.read().m_Mesh for z in g.m_Component if z.component.type.name=='MeshFilter'),None)
  yield dict(name=g.m_Name,id=c.m_PathID,mesh=mesh.m_PathID if mesh else 0,materials=[m.m_PathID for m in v.m_Materials])
 for child in t.m_Children:yield from inspect(child.read())
rows=[]
for group in range(4,21):
 for go in refs(objs[groups[group]].split('  parts:')[1]):
  t=player.m_Component[0].component.read()
  for i in indices(transform(go)):t=t.m_Children[i].read()
  name=t.m_GameObject.read().m_Name
  assert name==re.search('m_Name: (.*)',objs[go])[1].strip("'"),(group,name,re.search('m_Name: (.*)',objs[go])[1])
  rows.append(dict(group=group,part=name,renderers=list(inspect(t))))
allr=[x for r in rows for x in r['renderers']]
print(len(rows),len(allr),len(set(x['id'] for x in allr)),sum(bool(x['mesh']) for x in allr),sum(any(x['materials']) for x in allr))
Path('evidence/original-gear-check.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1),encoding='utf8')
