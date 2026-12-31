from pathlib import Path
import re, json, shutil, csv,hashlib
sandbox=Path('validation/BindProbe/Assets')
dest=Path('recreation/Recovered/Assets')
src=Path('../seleka-san/evidence')
out=dest/'Resources/SelekaPack'
data=json.loads((sandbox.parent/'seleka.json').read_text(encoding='utf8'))
assert not out.exists() and not (dest/'SelekaSource').exists()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def guid(p):return re.search('^guid: (\\w+)',p.read_text(),re.M)[1]
paths=[]
for key in ['SelekaSource','Resources/SelekaPack']:
 folder=sandbox/key
 paths.append(folder.with_suffix('.meta'))
 paths.extend(p for p in folder.rglob('*') if p.is_file() and ('Clips' not in p.parts or p.name.startswith('OpenCloseWithPinpon.')))
guids={guid(p) for p in paths if p.suffix=='.meta'}
guids.add(guid(dest/'Restored/SelestiaOutfit.cs.meta'))
body=dest/'zzz-externalencryptasset/trial/selestia/Selestia_body.asset'
assert sha(body)==sha(sandbox/'Body.asset')
for p in paths:
 q=dest/p.relative_to(sandbox)
 q.parent.mkdir(parents=True,exist_ok=True)
 if p.name=='OpenDoorWithPinpon.anim':
  # Remove only the original script curve whose assembly isn't part of this project.
  s=p.read_text(encoding='utf8')
  token='f333be37bf39d6b225bd926a8744d0a9'
  for indent in ['  ','    ']:
   needle='\n'+indent+'- serializedVersion: 2\n'
   pos=s.index(token)
   a=s.rindex(needle,0,pos); b=s.index(needle,pos)
   assert b-a<20000 and '114' in s[a:b]
   s=s[:a]+s[b:]
  assert token not in s
  q.write_text(s,encoding='utf8')
 else:shutil.copyfile(p,q)
 if p.suffix in ('.asset','.mat','.prefab','.anim'):
  refs=set(re.findall('guid: ([a-f0-9]{32})',q.read_text(encoding='utf8')))
  unknown=[g for g in refs-guids if not g.startswith('0000000000000000')]
  assert not unknown,(q,unknown)
for t in ['wardrobe','props','npc-parts','npc-textures']:
 shutil.copyfile(src/(t+'.csv'),dest/'SelekaSource'/(t+'.csv'))
shutil.copyfile(sandbox.parent/'seleka.json',dest/'SelekaSource'/'SourceIndex.json')
with open('validation/seleka-assets.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['path','sha256'])
 for folder in (dest/'SelekaSource',out):
  for p in sorted(folder.rglob('*')):
   if p.is_file() and p.suffix!='.meta':w.writerow([p.relative_to(dest),sha(p)])
print('checked',len(paths),'files',len(guids),'guids',sha(body))

