from pathlib import Path
import csv, json, sys, hashlib, re, collections, zlib
import tree_sitter as ts, tree_sitter_c_sharp as cs
import yaml
V=Path(__file__).resolve().parent
M=V.parents[1];P=M/'recreation/Recovered';A=P/'Assets';N=M.parent/'ntr-master'
def text(p):return p.read_text(encoding='utf-8-sig')
def read(p):return json.loads(text(p))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def rows(p):return list(csv.reader(open(p,encoding='utf-8-sig')))[1:]
def guid(p):return re.search(r'^guid: (\w+)',text(Path(str(p)+'.meta')),re.M)[1]
parser=ts.Parser(ts.Language(cs.language()))
for p in [A/'Restored/GearLab.cs',A/'Restored/SourceWardrobe.cs',A/'Restored/SourceWardrobeUrp.cs',A/'Editor/ManakaMaterialImporter.cs',*(A/'ManakaRendering').glob('*.cs')]:
 assert not parser.parse(p.read_bytes()).root_node.has_error,p
 assert Path(str(p)+'.meta').exists()
assert 'm_MSAA: 4' in text(A/'ManakaRendering/ManakaURP.asset')
assert 'outline: 0\n' in text(A/'ManakaRendering/ManakaRenderer.asset')
look=text(A/'ManakaRendering/GearLabLook.cs')
assert all(key in look for key in ['TonemappingMode.ACES','AntialiasingQuality.High','SubpixelMorphologicalAntiAliasing','ambientProbe=sh','1.5f'])
assert len(re.search('coeff=\\{(.+?)\\}',look)[1].split(','))==27
print('Studio C# syntax, AA, light and probe OK')
shaders={}
for folder in [P/'Packages/jp.lilxyzw.liltoon/Shader',A/'Resources/ManakaToon',Path('D:/unity/Editor/Data/Resources/PackageManager/BuiltInPackages/com.unity.render-pipelines.universal/Shaders')]:
 for p in folder.rglob('*.shader'):
  s=text(p);m=re.search(r'^\s*Shader\s+"([^"]+)"',s,re.M)
  if m and Path(str(p)+'.meta').exists():shaders[m[1]]=guid(p)
  if p.name.startswith('Manaka_NTRMaster'):
   assert s.count('{')==s.count('}')
   for i in re.findall(r'#include "(Packages/[^"]+)"',s):assert (P/i).exists() or (Path('D:/unity/Editor/Data/Resources/PackageManager/BuiltInPackages')/i[9:]).exists(),i
bank=A/'Resources/ManakaToon'
for root in ('HypnoCast','LoveRoom','NTRMaster','HypnoWorker','LoveHotel','Roxanne'):
 q=A/'StreamingAssets'/root
 tex={};material=set()
 for rel in ['catalog.json','Appearance/profiles.json','Urp/materials.json','Shop/catalog.json','Native/look.json']:
  if not (q/rel).exists():continue
  c=read(q/rel)
  for t in c.get('textures',[]):tex[t['id']]=t
  material.update(m['id'] for m in c.get('materials',[]))
 current=read(q/'Urp/materials.json')
 profiles={r['id']:r for r in current['profiles']}
 assert len(profiles)==len(current['profiles']) and set(profiles)==material
 for r in profiles.values():
  key=r['shader']
  assert shaders[key] in text(bank/(key.replace('/','_').replace(' ','_')+'.mat')),key
  assert all(m['id'] in tex and len(m['uv'])==4 for m in r['maps'])
 if root=='NTRMaster':
  orig=read(N/'evidence/original.json')
  for k,r in profiles.items():
   assert {t['key']:t['id'] for t in r['maps']}==orig[k]['maps']
  for r in read(q/'catalog.json')['meshes']:
   if r.get('extraUV'):assert (q/(r['id']+'.uv.bytes')).stat().st_size==16856*16
 if root=='HypnoWorker':
  for k,key,t,v in rows(V/'recovered.csv'):
   assert any(x['key']==key and x['id']=='extra:'+t for x in profiles[k]['maps'])
   assert any(x['key']=='_ReflectionCubeOverride' and x['value']==float(v) for x in profiles[k]['numbers'])
 if current['textures']:
  with open(q/'Urp/extra.rxb','rb') as f:
   for r in current['textures']:
    assert f.tell()==r['offset']
    data=zlib.decompress(f.read(r['length']),-15);assert len(data)==r['size']
    if r.get('cube'):assert len(data)==6*sum(((max(1,r['width']>>i)+3)//4)**2*(8 if r['format']==10 else 16) for i in range(r['mips']))
   assert not f.read(1)
 if root=='HypnoCast':
  for r in tex.values():
   stream=(A/'StreamingAssets/HypnoWorker'/r['shared']) if r.get('shared') else q/'textures.rxb'
   with open(stream,'rb') as f:
    f.seek(r['offset'])
    assert len(zlib.decompress(f.read(r['length']),-15))==r['size']
  for file,h in rows(M.parent/'hypnoworker/evidence/cast-manifest.csv'):assert sha(A/file)==h,file
  print(root,len(profiles),'profiles',len(tex),'textures and native cast manifest OK',flush=True)
  continue
 if root=='LoveRoom':
  with open(q/'textures.rxb','rb') as f:
   for r in tex.values():
    assert f.tell()==r['offset']
    assert len(zlib.decompress(f.read(r['length']),-15))==r['size']
   assert not f.read(1)
  print(root,len(profiles),'profiles',sum(x['mips']>1 for x in tex.values()),'inline mip chains',flush=True)
  continue
 base=A/'StreamingAssets/ManakaMips'
 mip=read(base/(root+'.json'))['textures']
 with open(base/(root+'.rxb'),'rb') as f:
  for r in mip:
   first=tex[r['id']]
   assert first['mips']==1 and all(r[n]==first[n] for n in ('width','height','format'))
   f.seek(r['offset'])
   data=zlib.decompress(f.read(r['length']),-15)
   assert len(data)==r['size']==sum(((max(1,r['width']>>j)+3)//4)*((max(1,r['height']>>j)+3)//4)*(8 if r['format']==10 else 16) for j in range(1,r['mips']))
 print(root,len(profiles),'profiles',sum(len(x['maps']) for x in profiles.values()),'texture slots',len(mip),'mip chains',flush=True)
assert not any(int(r[3]) for r in rows(N/'evidence/clearance-confirm.csv'))
print('Garment penetration candidates under -1mm: 0')
known={}
for folder in [A,P/'Packages/jp.lilxyzw.liltoon',Path('D:/unity/Editor/Data/Resources/PackageManager/BuiltInPackages/com.unity.render-pipelines.universal')]:
 for p in folder.rglob('*.shader'):
  if Path(str(p)+'.meta').exists():known[guid(p)]=p
count=0
for path,old,dest in rows(M/'validation/urp/materials.csv'):
 if dest=='preserved':continue
 s=text(P/path)
 match=re.search(r'^Material:\s*$(.*?)(?=^--- |\Z)',s,re.M|re.S);assert match,path
 m=re.search(r'm_Shader: \{fileID: \d+, guid: (\w+)',match[1]);assert m and m[1] in known,path
 count+=1
print('Migrated material shader references',count)
for root in ['hypnoworker','roxanne','lovehotel','ntr-master','love-room']:
 for file,h in rows(M.parent/root/'evidence/manifest.csv'):assert sha(A/file)==h,file
 print(root,'runtime manifest OK',flush=True)
print('Visual integration static OK')

