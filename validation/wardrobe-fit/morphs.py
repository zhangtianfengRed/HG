# Run from the main project's validation/wardrobe-fit folder. All generation is data-only.
import os,sys,struct
from pathlib import Path
Z=Path.cwd()
which=sys.argv[1]
assert which in ('Roxanne','HypnoWorker')
rox=which=='Roxanne'
src=Z.parents[1].parent/which.lower()
sys.path.insert(0,str(src/'analysis'))
os.chdir(src)
from geo import *
import hashlib
package=Z/'staging'/which
package.mkdir(exist_ok=True,parents=True)
catalog=json.loads((target/'StreamingAssets'/which/'catalog.json').read_text(encoding='utf-8-sig'))
bodyKey,faceKey=('452046','451648') if rox else ('189607','192133')
bodyRef=rs[int(bodyKey)]
faceRef=rs[int(faceKey)]
if rox:db['Library/unity default resources']=load('Resources/unity default resources')
roster={p:i for i in catalog['items'] for p in i['parts']}
hero=d['gid']
modelKeys={'skin':bodyRef,'face':faceRef}
def xyz(x):return [x.x,x.y,x.z]
records={}
for q in catalog['meshes']:
 k=q['id'];r=pr[k]
 if roster[k]['floor']:continue
 m=lookup(r['mesh']).read()
 records[k]=[(x.name,r['weights'][i] if i<len(r['weights']) else 0) for i,x in enumerate(m.m_Shapes.channels)]
(Z/(which+'-morphs.json')).write_text(json.dumps(records,ensure_ascii=False),encoding='utf8')
print('done',len(records))
