from body import *
import sys
for source,body,face in [('Roxanne','452046','451648'),('HypnoWorker','189607','192133')]:
 root=P.parent/source.lower();sys.path.insert(0,str(root/'analysis'))
 for mod in ['core','source']:sys.modules.pop(mod,None)
 os.chdir(root)
 import source as S
 print(source,flush=True)
 for k in (body,face):
    r=S.rs[int(k)];m=S.lookup(r['mesh']).read()
    print('channels',[(j,c.name) for j,c in enumerate(m.m_Shapes.channels) if (k==body and j<58) or (k==face and re.search('blink|jawopen|close|mouth_a',c.name,re.I))][:62])
    for mat in set(r['mats']):
        z=S.lookup(mat).read();p=z.m_SavedProperties
        print(mat,z.m_Name,z.m_CustomRenderQueue,[(k,v.m_Texture.path_id) for k,v in p.m_TexEnvs if v.m_Texture.path_id and k in ['_MainTex','_BaseMap','_BumpMap','_BaseColorMap','_AlphaMask','_EmissionMap','_DetailAlbedoMap','_ColorMask']][:5])
 print('done',flush=True)

