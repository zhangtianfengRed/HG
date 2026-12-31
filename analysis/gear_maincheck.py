from pathlib import Path
import sys,json,re,collections
sys.path.insert(0,'D:/rev/tools/python-unity')
import UnityPy
d=Path(Path('input/source.txt').read_text().strip())/'SecretFlasherManaka_Data'
e=UnityPy.load(str(d/'data.unity3d'))
out=collections.defaultdict(list)
for o in e.objects:
 if o.type.name not in ['Mesh','Material','SkinnedMeshRenderer','AssetBundle','Texture2D']: continue
 if o.type.name=='SkinnedMeshRenderer':
  x=o.read()
  out[o.type.name].append([x.m_GameObject.read().m_Name,x.m_Mesh.m_PathID])
 else:
  o.reset()
  out[o.type.name].append(o.reader.read_aligned_string())
Path('evidence/current-main-assets.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding='utf8')
for k,values in out.items():
 print(k,len(values),[x for x in values if re.search('Tactical.Maid|W_Gal|OpenBackSweater|Cultist|Jailer|Bunny|Selestia_costume|Succbuss|LatexPony|schoolgal',str(x),re.I)][:16])
