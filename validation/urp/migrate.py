from edit import *
def shader(s):
 r=re.search('m_Shader: {fileID: ([-0-9]+)(?:, guid: (\\w+))?',s)
 if not r:return '?'
 return sh(original(legacy[r[2]])) if r[2] in legacy else str(r[1])
def convert(p,s,name):
 character=p.relative_to(A).parts[0] in ('Resources','zzz-externalencryptasset','DecryptedBundle')
 uts=name.startswith('UnityChanToonShader/')
 if name in vendor:dest=name
 elif name in ('46','47') or uts:
  mode=int(float((re.search(' _Mode: (.*)',s) or ['','0'])[1]))
  if uts:mode=2 if 'TransClipping' in name else 1 if 'Clipping' in name else 0
  variant=('Transparent' if mode>=2 else 'Cutout' if mode else '')+('Outline' if uts and 'NoOutline' not in name else '')
  dest=('Hidden/lilToon'+variant if variant else 'lilToon') if character or uts else 'Universal Render Pipeline/Lit'
 else:return s,'preserved'
 g=vendor[dest] if dest in vendor else guid(urp/'Shaders/Lit.shader')
 s=re.sub('m_Shader: {.*}',f'm_Shader: {{fileID: 4800000, guid: {g}, type: 3}}',s)
 if name in vendor:return s,dest
 def match(k):
  return re.search(r'^(?:    - |      )'+k+r':([^\n]*(?:\n        [^\n]+)*)',s,re.M)
 def val(k,default='0'):
  r=match(k);return r[1].strip() if r else str(default)
 def tex(k):return match(k) and 'fileID: 0}' not in match(k)[1]
 def setp(k,v,kind='Floats'):
  nonlocal s
  r=match(k)
  if r:s=s[:r.start(1)]+v+s[r.end(1):]
  else:
   r=re.search('^    m_'+kind+':(?: *\\[\\]| *\\{\\})? *$',s,re.M)
   assert r,(p,k)
   pre='    - ' if '\n    - _' in s else '      '
   s=s[:r.start()]+'    m_'+kind+':\n'+pre+k+':'+v+s[r.end():]
 def num(k,v):setp(k,' '+str(v))
 def copy(k,d,t='Colors'):
  if match(k):setp(d,match(k)[1],t)
 def keyword(word):
  nonlocal s
  if '\n  - '+word+'\n' in s:return
  s=re.sub(r'  m_ValidKeywords:(?: \[\])?','  m_ValidKeywords:\n  - '+word,s,count=1)
 if dest not in vendor:
  copy('_MainTex','_BaseMap','TexEnvs');copy('_Color','_BaseColor')
  num('_Smoothness',val('_GlossMapScale') if tex('_MetallicGlossMap') or tex('_SpecGlossMap') else val('_Glossiness','.5'))
  num('_WorkflowMode',0 if name=='47' else 1)
  num('_Surface',int(mode>=2));num('_Blend',int(mode==3));num('_AlphaClip',int(mode==1))
  num('_SrcBlend',5 if mode==2 else 1);num('_DstBlend',10 if mode>=2 else 0)
  num('_SrcBlendAlpha',1);num('_DstBlendAlpha',10 if mode>=2 else 0);num('_ZWrite',int(mode<2))
  num('_BlendModePreserveSpecular',int(mode==3))
  if mode>=2:keyword('_SURFACE_TYPE_TRANSPARENT')
  if mode==3:keyword('_ALPHAPREMULTIPLY_ON')
  if mode==1:keyword('_ALPHATEST_ON')
  if name=='47':keyword('_SPECULAR_SETUP')
  if tex('_MetallicGlossMap') or tex('_SpecGlossMap'):keyword('_METALLICSPECGLOSSMAP')
  if tex('_BumpMap'):keyword('_NORMALMAP')
  if tex('_OcclusionMap'):keyword('_OCCLUSIONMAP')
  if tex('_ParallaxMap'):keyword('_PARALLAXMAP')
 else:
  num('_UseShadow',1)
  num('_TransparentMode',2 if mode>=2 else mode)
  num('_SrcBlend',1);num('_DstBlend',10 if mode>=2 else 0)
  num('_SrcBlendAlpha',1);num('_DstBlendAlpha',10 if mode>=2 else 0)
  num('_AlphaToMask',int(mode==1))
  if mode>=2:num('_ZWrite',val('_ZWriteMode',1) if uts else 0)
  if uts:
   for k,d in [('_BaseColor','_Color'),('_1st_ShadeColor','_ShadowColor'),('_2nd_ShadeColor','_Shadow2ndColor'),('_Outline_Color','_OutlineColor'),('_Emissive_Color','_EmissionColor')]:copy(k,d)
   for k,d in [('_NormalMap','_BumpMap'),('_1st_ShadeMap','_ShadowColorTex'),('_2nd_ShadeMap','_Shadow2ndColorTex'),('_Emissive_Tex','_EmissionMap'),('_Outline_Sampler','_OutlineWidthMask')]:
    if tex(k):copy(k,d,'TexEnvs')
   if not tex('_MainTex') and tex('_BaseMap'):copy('_BaseMap','_MainTex','TexEnvs')
   num('_Cull',val('_CullMode',2));num('_OutlineWidth',val('_Outline_Width'))
   num('_Cutoff',max(.001,float(val('_Clipping_Level'))))
   if mode and tex('_ClippingMask') and val('_IsBaseMapAlphaAsClippingMask')=='0':
    copy('_ClippingMask','_AlphaMask','TexEnvs');num('_AlphaMaskMode',1)
    if val('_Inverse_Clipping')=='1':num('_AlphaMaskScale',-1);num('_AlphaMaskValue',1)
   if 'Stencil' in name:
    num('_StencilRef',val('_StencilNo',1));num('_StencilComp',6 if 'StencilOut' in name else 8);num('_StencilPass',2 if 'StencilMask' in name else 0)
    if 'StencilMask' in name:s=s.replace('m_CustomRenderQueue: -1','m_CustomRenderQueue: '+str(2999 if mode>=2 else 1999))
  else:
   num('_Smoothness',val('_Glossiness','.25'));num('_UseReflection',int(float(val('_Metallic'))>0 or tex('_MetallicGlossMap') is True or float(val('_Glossiness'))>0))
   if mode>=2:num('_Cutoff','.001')
  num('_UseBumpMap',int(bool(tex('_BumpMap'))));num('_UseEmission',int(bool(tex('_EmissionMap')) or '_EMISSION\n' in s))
 if mode and 'm_CustomRenderQueue: -1' in s:s=s.replace('m_CustomRenderQueue: -1','m_CustomRenderQueue: '+str(3000 if mode>=2 else 2450))
 return s,dest
rows=[]
for p in sorted(A.rglob('*.mat')):
 if 'ManakaToon' in p.parts:continue
 s=original(p);name=shader(s);out,dest=convert(p,s,name)
 if out!=s:write(p,out)
 rows.append([p.relative_to(P).as_posix(),name,dest])
print(len(rows),collections.Counter(r[2] for r in rows))
with (work/'materials.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows([['path','source','destination']]+rows)

