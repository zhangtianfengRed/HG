from edit import *
from source import lookup,base
import texture2ddecoder as decoder, zlib,shutil
q=A/'StreamingAssets/HypnoWorker'
def readjson(p):return json.loads(text(p))
db=readjson(M/'渲染/HypnoWorker/materials.json');shaders=readjson(M/'渲染/HypnoWorker/shaders.json')
rows=[];texs={};pack=work
common={t['id'] for f in ['catalog.json','Appearance/profiles.json'] for t in readjson(q/f)['textures']}
for f in ['catalog.json','Shop/catalog.json','Native/look.json']:
 obj=readjson(q/f);known={t['id'] for t in obj['textures']}
 for r in obj['materials']:
  rid=r['id'];m=db[rid.removeprefix('hw:')];name=shaders[m['shader']]['name']
  assert name in vendor or name=='Universal Render Pipeline/Lit'
  maps=[]
  for k,v in m['maps'].items():
   tid=v['texture']
   if not tid:continue
   if 'hw:'+tid in known:tid='hw:'+tid
   elif tid not in common and tid not in known:
    if lookup(tid).type.name=='Cubemap' and lookup(tid).read().m_TextureFormat in (28,29):
     print("unsupported cube",rid,k,tid);continue
    texs.setdefault(tid,set()).add(k);tid='extra:'+tid
   maps.append(dict(key=k,id=tid,uv=v['scale']+v['offset']))
  rows.append(dict(id=rid,shader=name,queue=m['queue'],keywords=m['keywords'] or [],disabled=m['disabled'],numbers=[dict(key=k,value=v) for k,v in m['floats'].items()],colors=[dict(key=k,value=v) for k,v in m['colors'].items()],maps=maps))
print(len(rows),len(texs),collections.Counter(lookup(t).read().m_TextureFormat for t in texs),collections.Counter(type(t['keywords']).__name__ for t in rows),flush=True)
images=[];evidence=[]
def rkey(t):
 z=lookup(t).read().m_StreamData
 return z.path,z.offset
with (pack/'extra.rxb').open('wb') as fout:
 handles={}
 for ti,t in enumerate(sorted(texs,key=rkey)):

    if ti%40==0:print('image',ti,len(texs),fout.tell()//1048576,flush=True)
    a=lookup(t).read();z=a.m_StreamData;fmt=a.m_TextureFormat
    if z.size:
        if z.path not in handles:handles[z.path]=(base/z.path).open('rb')
        h=handles[z.path];h.seek(z.offset);src=h.read(z.size)
        assert len(src)==z.size
    else:src=bytes(a.image_data)
    raw=src;mip=a.m_MipCount
    if fmt in [28,29]:
        raw=decoder.unpack_unity_crunch(src);mip=1;fmt={28:10,29:12}[fmt]
    assert fmt in [4,10,12,24,25,27,63],(t,fmt)
    expected=0
    for j in range(mip):
        w=max(1,a.m_Width>>j);h=max(1,a.m_Height>>j)
        expected+=w*h*(4 if fmt==4 else 1) if fmt in (4,63) else ((w+3)//4)*((h+3)//4)*(8 if fmt==10 else 16)
    cube=lookup(t).type.name=='Cubemap'
    if cube:expected*=6
    assert len(raw)>=expected,(t,fmt,len(raw),expected)
    raw=raw[:expected]
    assert shutil.disk_usage(pack).free>400*1024**2,'disk space'
    stream=zlib.compressobj(2,zlib.DEFLATED,-15)
    payload=stream.compress(raw)+stream.flush()
    assert zlib.decompress(payload,-15)==raw
    images.append(dict(id=t,cube=cube,name=a.m_Name,width=a.m_Width,height=a.m_Height,format=fmt,mips=mip,linear=a.m_ColorSpace==0,offset=fout.tell(),length=len(payload),size=len(raw)))
    evidence.append([t,a.m_Name,a.m_Width,a.m_Height,a.m_TextureFormat,fmt,mip,'/'.join(sorted(texs[t])),z.path,z.offset,len(src),hashlib.sha256(src).hexdigest(),fout.tell(),len(payload)])
    fout.write(payload)

for t in images:t['id']='extra:'+t['id']
with (work/'extra.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow("id name width height format runtimeFormat mips keys source offset length sha256 packedOffset packedLength".split());w.writerows(evidence)
asset(q/'Urp/extra.rxb',(pack/'extra.rxb').read_bytes())
asset(q/'Urp/materials.json',json.dumps(dict(profiles=rows,textures=images),ensure_ascii=False,allow_nan=False,separators=(',',':')))
print('Done',len(images))
