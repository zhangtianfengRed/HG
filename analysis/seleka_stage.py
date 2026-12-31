from pathlib import Path
import csv,re,shutil,json,hashlib
base=Path('extracted/SelekaStatic/ExportedProject/Assets')
src=Path('../seleka-san/evidence')
dst=Path('validation/BindProbe/Assets/SelekaSource')
dst.mkdir(exist_ok=True)
def guid(p):return re.search('^guid: (\\w+)',Path(str(p)+'.meta').read_text(),re.M)[1]
def raw(p):return p.read_text(encoding='utf8')
def table(n):return list(csv.DictReader(open(src/(n+'.csv'),encoding='utf-8-sig')))
def copy(p,sub=''):
 q=dst/sub/p.name;q.parent.mkdir(exist_ok=True)
 if not q.exists():shutil.copyfile(p,q)
 return str(q.relative_to(dst)).replace('\\','/')
def val(s,k,default=''):
 m=re.search(r'^ +'+k+': (.*)',s,re.M)
 return m[1] if m else default
def matrefs(s):
 return re.findall('guid: ([a-f0-9]{32})',s.split('  m_Materials:')[1].split('\n  m_')[0])
mats={guid(p):p for p in (base/'Material').glob('*.mat')}
textures={guid(p):p for p in (base/'Texture2D').glob('*.png')}
meshes={guid(p):p for p in (base/'Mesh').glob('*.asset')}
pref={}
for ch in set(x['character'] for x in table('npc-parts') if x['scope']=='prefab'):
 s=raw(base/'GameObject'/(ch+'.prefab'))
 for a in s.split('\nSkinnedMeshRenderer:\n')[1:]:
  a=a.split('--- !u!')[0]
  key=re.search('m_Mesh: .*guid: (\\w+)',a)
  if key:pref[ch,meshes[key[1]].stem]=matrefs(a)
materials={}
def material(g):
 if g in materials:return g
 p=mats[g];s=raw(p)
 def texture(k):
  match=re.search(r' +'+k+r':\n +m_Texture: .*guid: (\w+)',s)
  return copy(textures[match[1]],'Textures') if match and match[1] in textures else ''
 color=[float(v) for v in re.findall(r': ([^,}]+)',val(s,'_Color','{r: 1, g: 1, b: 1, a: 1}'))]
 materials[g]=dict(id=g,name=p.stem,tex=texture('_MainTex') or texture('_BaseMap'),color=color,source=str(p.relative_to(base)))
 return g
ids={}
for x in table('npc-parts'):
 if x['scope']=='prefab' and int(x['bones']):
  keys=x['materials'].split(' | ')
  refs=pref.get((x['character'],x['mesh'].split(' [')[0]),[])
  for a,b in zip(keys,refs):ids[a]=b
items=[];seen=set()
for x in table('npc-parts'):
 if not int(x['bones']):continue
 n=x['mesh'].split(' [')[0]; ch=x['character']
 slots=x['materials'].split(' | ')
 keep=list(range(len(slots)))
 if 'body' in n.lower():keep=[i for i,k in enumerate(slots) if 'Mat_Clothes' in k]
 if not keep:continue
 key=(n,tuple(slots[i] for i in keep))
 if key in seen:continue
 seen.add(key)
 refs=pref.get((ch,n),[])
 use=[]
 for i in keep:
  mat=slots[i].split(' [')[0]
  candidates=[g for g,p in mats.items() if p.stem==mat or p.stem.startswith(mat+'_') and val(raw(p),'m_Name')==mat]
  if i<len(refs) and refs[i] in mats and val(raw(mats[refs[i]]),'m_Name')==mat:g=refs[i]
  elif slots[i] in ids:g=ids[slots[i]]
  elif mat=='Shirt' and 'sharedassets5' in slots[i]:g=next(g for g in candidates if g not in ids.values())
  elif len(candidates)==1:g=candidates[0]
  else:raise Exception((ch,n,mat,candidates))
  use.append(material(g))
 k=n.lower()
 slot=6 if 'hair' in k else 7 if any(t in k for t in ['headset','hat','mask']) else 8 if 'underwear' in k else 5 if 'shoe' in k else 2 if 'skirt' in k or 'pants' in k else 1 if 'shirt' in k or 'tank' in k or 'suits_' in k else 0
 items.append(dict(name=n,group=ch,slot=slot,mesh=copy(base/'Mesh'/(n+'.asset'),'Mesh'),materials=use,keep=keep,bones=int(x['bones']),source=x['renderer'],origin=x['mesh']))
props={}
want={g:p for g,p in meshes.items() if re.match(r'^(park_bench_LOD0|Doorbell_0[123]|Vending_Machine_0[12]_LOD0)$',p.stem)}
for p in base.rglob('*.unity'):
 s=raw(p)
 if not any(g in s for g in want):continue
 targets={}
 for m in re.finditer(r'\nMeshFilter:\n(.*?)(?=\n--- !u!)',s,re.S):
  ref=re.search('m_Mesh: .*guid: (\\w+)',m[1])
  if ref and ref[1] in want:targets[val(m[1],'m_GameObject')]=want[ref[1]]
 for m in re.finditer(r'\nMeshRenderer:\n(.*?)(?=\n--- !u!)',s,re.S):
  q=targets.get(val(m[1],'m_GameObject'))
  if q and q.stem not in props:props[q.stem]=dict(name=q.stem,mesh=copy(q,'Mesh'),materials=[material(g) for g in matrefs(m[1])],source=p.stem)
clips=[]
for p in (base/'AnimationClip').glob('*.anim'):
 s=raw(p)
 if 'RightFootQ' in s or 'Spine' in s or p.stem=='OpenCloseWithPinpon':
  clips.append(copy(p,'Clips'))
data=dict(items=items,materials=list(materials.values()),props=list(props.values()),clips=clips)
Path('validation/BindProbe/seleka.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf8')
print(len(items),len(materials),list(props),len(clips),[m['name'] for m in materials.values() if not m['tex']])



