from inventory import *
import yaml,tree_sitter as ts,tree_sitter_c_sharp as cs,zlib
parser=ts.Parser(ts.Language(cs.language()))
issues=[]
def check(b,*msg):
 if not b:issues.append(msg)
changes=json.loads(text(work/'changes.json'))
# Check later edits against their integration manifest, retaining the prior hash check.
latest=M.parent/'ntr-master'
overlay=dict(list(csv.reader(open(latest/'evidence/manifest.csv',encoding='utf-8-sig')))[1:])
for k,(before,after) in changes.items():
 if k in ('Assets/Restored/SourceWardrobe.cs','Assets/Restored/SourceWardrobeAppearance.cs'):
  prior=latest/'validation/before'/M.name/'recreation/Recovered'/k
  check(hashlib.sha256(prior.read_bytes()).hexdigest()==after,'original integration',k)
  after=overlay[k[7:]]
 p=P/k
 check(hashlib.sha256(p.read_bytes()).hexdigest()==after,'changed',k)
 if before:check(hashlib.sha256((work/'before'/k).read_bytes()).hexdigest()==before,'backup',k)
 if k.endswith('.cs') and k.startswith('Assets/'):
  root=parser.parse(p.read_bytes()).root_node
  check(not root.has_error,'syntax',k)
 if k.endswith(('.shader','.cs')) and k.startswith('Assets/'):
  s=text(p);check(s.count('{')==s.count('}'),'balance',k)
 check(k.startswith('Packages/') or p.suffix.lower() not in ('.fbx','.anim','.prefab','.unity','.controller','.mesh'),'unexpected',k)
print(len(changes),'files, hashes and C# syntax',issues[:4],flush=True)
def docs(p):
 s=re.sub(r'^--- !u!\d+ &-?\d+.*','---',text(p),flags=re.M)
 return list(yaml.load_all(s,Loader=getattr(yaml,'CSafeLoader',yaml.SafeLoader)))
mats=list(csv.reader(open(work/'materials.csv',encoding='utf-8-sig')))[1:]
allguids=collections.defaultdict(list)
for folder in [A,P/'Packages/jp.lilxyzw.liltoon',urp,U/'com.unity.render-pipelines.core']:
 for p in folder.rglob('*.meta'):
  if 'Samples~' in p.parts or 'Documentation~' in p.parts:continue
  with p.open('rb') as file:find=re.search(rb'^guid: (\w+)',file.read(256),re.M)
  if find:allguids[find[1].decode()].append(p)
for g,files in allguids.items():
 if len(files)>1 and any('jp.lilxyzw.liltoon' in p.parts or 'ManakaRendering' in p.parts for p in files):issues.append(('collision',g,files))
pipe=A/'ManakaRendering/ManakaURP.asset';renderer=pipe.with_name('ManakaRenderer.asset')
for p in [pipe,renderer]:
 docs(p)
 for g in re.findall(r'guid: (\w+)',text(p)):check(len(allguids[g])==1,'reference',p.name,g)
check(guid(renderer) in text(pipe),'renderer')
check(guid(pipe) in text(P/'ProjectSettings/GraphicsSettings.asset'),'graphics')
quality=docs(P/'ProjectSettings/QualitySettings.asset')[0]['QualitySettings']['m_QualitySettings']
check(all(q['customRenderPipeline']['guid']==guid(pipe) for q in quality),'quality')
print('quality',len(quality),'refs',issues[:6],flush=True)
for k,source,dest in mats:
 if dest=='preserved':continue
 p=P/k
 try:d=docs(p)[0]['Material']
 except Exception as err:issues.append(('YAML',k,str(err)[:120]));continue
 check(len(allguids[d['m_Shader']['guid']])==1,'material',k)
 if dest.startswith('Hidden/lilToonTransparent') and 'lilToon' not in source:
  v=d['m_SavedProperties']['m_Floats']
  if isinstance(v,list):v={n:b for row in v for n,b in row.items()}
  check((v.get('_SrcBlend'),v.get('_DstBlend'),v.get('_TransparentMode'))==(1,10,2),'transparent mode',k)
 if dest=='Universal Render Pipeline/Lit':
  saved=d['m_SavedProperties']
  for section,key in [('m_TexEnvs','_BaseMap'),('m_Colors','_BaseColor')]:
   v=saved[section]
   if isinstance(v,list):v={n:b for row in v for n,b in row.items()}
   check(key in v,'missing',key,k)
print('materials',len(mats),'issues',len(issues),issues[:5],flush=True)
for q in (A/'StreamingAssets').glob('*/Urp'):
 base=q.parent
 def read(path):return json.loads(text(base/path))
 d=read('Urp/materials.json');cat=read('catalog.json')
 ids={r['id'] for r in cat['materials']}
 common={x['id'] for t in [cat,read('Appearance/profiles.json'),d] for x in t['textures']}
 scopes={}
 for f in ['Shop/catalog.json','Native/look.json']:
  if not (base/f).is_file():continue
  special=read(f)
  for r in special['materials']:
   if r['id'] not in ids:scopes[r['id']]=common|{x['id'] for x in special['textures']}
 rows=d['profiles'];seen={x['id'] for x in rows}
 check(len(rows)==len(seen),'duplicates',base.name)
 check(seen<=ids|scopes.keys(),'orphans',base.name)
 check(seen==ids|scopes.keys(),'coverage',base.name)
 for row in rows:
  for t in row['maps']:
   check(t['id'] in scopes.get(row['id'],common),'map',base.name,row['id'],t['id'])
  bank=A/'Resources/ManakaToon'/(row['shader'].replace(' ','_').replace('/','_')+'.mat')
  check(bank.is_file() and vendor.get(row['shader'],guid(urp/'Shaders/Lit.shader')) in text(bank),'bank',row['shader'])
  check(all(len(c['value'])==4 for c in row['colors']),'vec4')
 if d['textures']:
  with open(q/'extra.rxb','rb') as f:
   for t in d['textures']:
    check(t['offset']==f.tell(),'offset',t['id'])
    data=zlib.decompress(f.read(t['length']),-15)
    check(len(data)==t['size'],'size',t['id'])
    if t['cube']:
     blocks=sum(((max(1,t['width']>>j)+3)//4)**2 for j in range(t['mips']))
     check(len(data)==blocks*6*(8 if t['format']==10 else 16),'cube',t['id'])
   check(not f.read(1),'trailing bytes')
 print(base.name,len(rows),'profiles',len(ids|scopes.keys()),'total',len(d['textures']),'extra',sum(len(r['maps']) for r in rows),'maps',len(issues),'issues',flush=True)
for root in ['hypnoworker','roxanne','lovehotel','ntr-master']:
 for k,sig in list(csv.reader(open(M.parent/root/'evidence/manifest.csv',encoding='utf-8-sig')))[1:]:
  with open(A/k,'rb') as f:check(hashlib.file_digest(f,'sha256').hexdigest()==sig,'manifest',root,k)
print('issues',len(issues),issues[-6:])
assert not issues

