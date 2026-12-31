from edit import *
settings=P/'ProjectSettings/ProjectSettings.asset'
write(settings,original(settings).replace('    Standalone: UNITY_POST_PROCESSING_STACK_V2\n','    Standalone: UNITY_POST_PROCESSING_STACK_V2;LILTOON_DISABLE_OPTIMIZATION\n'))
p=A/'StreamingAssets/HypnoWorker/Urp/materials.json'
d=json.loads(text(p));src=json.loads(text(M/'渲染/HypnoWorker/materials.json'))
missing=[]
for r in d['profiles']:
 for key,t in src[r['id'].removeprefix('hw:')]['maps'].items():
  if not t['texture'] or any(m['key']==key for m in r['maps']):continue
  assert key=='_ReflectionCubeTex'
  for v in r['numbers']:
   if v['key']=='_ReflectionCubeOverride':v['value']=0
  missing.append([r['id'],key,t['texture'],'environment'])
write(p,json.dumps(d,ensure_ascii=False,allow_nan=False,separators=(',',':')))
with (work/'reflection-fallback.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows([['id','key','texture','fallback']]+missing)
print('fallback',len(missing))

