from edit import *
import zlib
def read(p):return json.loads(text(p))
import UnityPy,texture2ddecoder as decoder
from functools import lru_cache
Drox=Path(text(M.parent/'roxanne/input/source.txt').strip())/'Roxanne_Data'
@lru_cache(None)
def bundle(fn):return UnityPy.Environment().load_file(str(Drox/fn))
missing=[]
for n in ['LoveHotel','Roxanne']:
 q=A/'StreamingAssets'/n;L=M.parent/'lovehotel'
 db=read(L/'evidence/original.json' if n=='LoveHotel' else M/'validation/wardrobe-fit/review/Roxanne-original.json')
 rows=[];images=[];data=bytearray()
 inputs=[read(q/'catalog.json'),read(q/'Appearance/profiles.json')]
 if (q/'Native/look.json').exists():inputs.append(read(q/'Native/look.json'))
 mats={m['id']:m for t in inputs for m in t.get('materials',[])}
 ids={t['id'] for d in inputs for t in d['textures']}
 for rid,m in db.items():
  name=m['shader'];r=mats[rid];maps=[]
  if name not in vendor and name!='Universal Render Pipeline/Lit':
   assert n=='Roxanne'
   unlit=name=='Unlit/Texture'
   blend=m['f'].get('_Mode',0)>=2 or r.get('transparent',False)
   cut=2450<=r['queue']<2500
   name='Hidden/lilToonTransparent' if blend else 'Hidden/lilToonCutout' if cut else 'lilToon'
   gloss=m['f'].get('_Glossiness',r['gloss'])
   m['f']=dict(_UseShadow=int(not unlit),_AsUnlit=int(unlit),_Smoothness=gloss,_Metallic=r['metallic'],_UseReflection=int(not unlit and (gloss>0 or r['metallic']>0)),_UseBumpMap=int(bool(r['bump'])),_BumpScale=m['f'].get('_BumpScale',1),_UseEmission=int(max(r['emission'][:3])>0),_Cutoff=.001 if blend else r['cut'])
   m['c']=dict(_Color=r['color'],_EmissionColor=r['emission'])
   m['maps']={k:v for k,v in m['maps'].items() if k in ('_MainTex','_MetallicGlossMap','_BumpMap','_EmissionMap')}
  for k,tid in m['maps'].items():
   if not tid:continue
   if tid not in ids:
    assert n=='Roxanne'
    key='extra:'+tid
    if key not in ids:
     fn,i=tid.split(':');o=bundle(fn).objects[int(i)];assert o.type.name=='Texture2D'
     a=o.read();z=a.m_StreamData;fmt=a.m_TextureFormat;mip=a.m_MipCount
     if z.size:
      with open(Drox/z.path,'rb') as src:src.seek(z.offset);raw=src.read(z.size)
     else:raw=bytes(a.image_data)
     if fmt in (28,29):raw=decoder.unpack_unity_crunch(raw);fmt={28:10,29:12}[fmt];mip=1
     expected=0
     for j in range(mip):
      w=max(1,a.m_Width>>j);h=max(1,a.m_Height>>j)
      expected+=w*h*{1:1,3:3,4:4,5:4,14:2,63:1}[fmt] if fmt in [1,3,4,5,14,63] else ((w+3)//4)*((h+3)//4)*(8 if fmt in [10,26] else 16)
     assert len(raw)>=expected,(tid,fmt,len(raw),expected)
     payload=zlib.compress(raw[:expected],2)[2:-4]
     images.append(dict(id=key,name=a.m_Name,cube=False,width=a.m_Width,height=a.m_Height,mips=mip,format=fmt,linear=a.m_ColorSpace==0,offset=len(data),length=len(payload),size=expected))
     data.extend(payload);ids.add(key)
    tid=key
   if k=='_ReflectionCubeTex':
    key='extra:'+tid
    if key not in ids:
     assert n=='LoveHotel'
     import UnityPy
     D=Path(text(L/'input/source.txt').strip())/'lovehotel_Data'
     fn,i=tid.split(':');o=UnityPy.Environment().load_file(str(D/fn)).objects[int(i)]
     t=o.read();z=t.m_StreamData
     assert o.type.name=='Cubemap' and t.m_TextureFormat==24
     with open(D/z.path,'rb') as src:src.seek(z.offset);raw=src.read(z.size)
     assert len(raw)==349552*6
     payload=zlib.compress(raw,2)[2:-4];assert zlib.decompress(payload,-15)==raw
     images.append(dict(id=key,name=t.m_Name,cube=True,width=t.m_Width,height=t.m_Height,mips=t.m_MipCount,format=t.m_TextureFormat,linear=True,offset=len(data),length=len(payload),size=len(raw)))
     data.extend(payload);ids.add(key)
    tid=key
   maps.append(dict(key=k,id=tid,uv=m['uv'].get(k,[1,1,0,0])))
  rows.append(dict(id=rid,shader=name,queue=r['queue'],numbers=[dict(key=k,value=v) for k,v in m['f'].items()],colors=[dict(key=k,value=v) for k,v in m['c'].items()],maps=maps))
 print(n,len(rows),len(mats),len(data))
 if data:asset(q/'Urp/extra.rxb',bytes(data))
 asset(q/'Urp/materials.json',json.dumps(dict(profiles=rows,textures=images),ensure_ascii=False,allow_nan=False,separators=(',',':')))
print(len(missing),collections.Counter(row[2] for row in missing).most_common(15))
with (work/'unmapped.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows([['source','material','key','texture']]+missing)

