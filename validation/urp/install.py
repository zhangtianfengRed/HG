from edit import *
for n in z.namelist():
 if n.startswith(prefix) and not n.endswith('/'):
  file=lil/n[len(prefix):];assert '..' not in file.parts
  write(file,z.read(n))
manifest=pkg/'manifest.json';lock=pkg/'packages-lock.json'
man=json.loads(original(manifest));dep=man['dependencies'];lk=json.loads(original(lock));dt=lk['dependencies']
for d in [urp,U/'com.unity.shadergraph',U/'com.unity.render-pipelines.core',U/'com.unity.render-pipelines.universal-config',lil]:
 cfg=json.loads(text(d/'package.json'))
 dt[d.name]=dict(version='file:'+d.name if d==lil else cfg['version'],depth=0 if d in (urp,lil) else 1,source='embedded' if d==lil else 'builtin',dependencies=cfg.get('dependencies',{}))
dep[urp.name]=dt[urp.name]['version']
search=U.parent/'Editor/com.unity.searcher-4.9.2.tgz'
sd=json.load(tarfile.open(search).extractfile('package/package.json'))
dep[sd['name']]='file:'+search.as_posix()
dt[sd['name']]=dict(version=dep[sd['name']],depth=0,source='local-tarball',dependencies=sd.get('dependencies',{}))
for p,obj in [(manifest,man),(lock,lk)]:
 obj['dependencies']=dict(sorted(obj['dependencies'].items()));write(p,json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
print('missing deps',set(k for v in dt.values() for k in v['dependencies'])-dt.keys())
for g,p in legacy.items():
 s=original(p);name=sh(s)
 if name in vendor:
  write(p,s.replace('"'+name+'"','"Hidden/RecoveredLegacy/'+g+'/'+name+'"',1))
renderer=render/'ManakaRenderer.asset';pipe=render/'ManakaURP.asset'
cs=render/'ManakaLookFeature.cs';fx=render/'ManakaLook.shader'
s=text(urp/'Runtime/Data/UniversalRendererData.asset').replace('m_Name: UniversalRendererData','m_Name: ManakaRenderer').replace('m_RendererFeatures: []','m_RendererFeatures:\n  - {fileID: 11400001}').replace('m_RendererFeatureMap: ','m_RendererFeatureMap: '+struct.pack('<q',11400001).hex())
s+=f"""
--- !u!114 &11400001
MonoBehaviour:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_GameObject: {{fileID: 0}}
  m_Enabled: 1
  m_EditorHideFlags: 0
  m_Script: {{fileID: 11500000, guid: {uid(cs)}, type: 3}}
  m_Name: ManakaLook
  m_EditorClassIdentifier: 
  m_Active: 1
  shader: {{fileID: 4800000, guid: {uid(fx)}, type: 3}}
  outline: 0.23
  width: 1
  contrast: 1.035
  saturation: 1.04
  vignette: 0.08
"""
asset(renderer,s)
s=text(next((urp/'Samples~').rglob('SSAO_Pipeline.asset'))).replace('SSAO_Pipeline','ManakaURP').replace('8e323ecf9b8164ce6b844dc7a91b241a',uid(renderer))
for k,v in [('RequireDepthTexture',1),('RequireOpaqueTexture',1),('MSAA',1),('ShadowDistance',40),('SupportsHDR',1)]:
 s=re.sub('m_'+k+': .*','m_'+k+': '+str(v),s)
asset(pipe,s)
for file,key in [('GraphicsSettings','m_CustomRenderPipeline'),('QualitySettings','customRenderPipeline')]:
 p=P/'ProjectSettings'/(file+'.asset');s=original(p)
 s=s.replace(key+': {fileID: 0}',key+': {fileID: 11400000, guid: '+uid(pipe)+', type: 2}').replace('m_LightsUseLinearIntensity: 0','m_LightsUseLinearIntensity: 1').replace('m_LightsUseColorTemperature: 0','m_LightsUseColorTemperature: 1')
 write(p,s)
print(len(changes),len(vendor),list(k for k in vendor if 'Multi' in k))

