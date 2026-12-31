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
from source import *
import hashlib,shutil,zlib,texture2ddecoder as decoder
pack=Z/'staging'/which;pack.mkdir(exist_ok=True,parents=True)
req=[452046,451648] if rox else [189607,192133]
ids=sorted({id for k in req for id in rs[k]['mats']})
def dump(label,data):
    (Z/(which+'-'+label+'.json')).write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf8')
def save(label,header,rows):
    with (Z/(which+'-'+label+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(header);w.writerows(rows)
def rgba(c):return [c.r,c.g,c.b,c.a]
def texnames(mname,refid):
    return ''
texs={};mats=[]
for id in ids:
 o=lookup(id);m=o.read();p=m.m_SavedProperties
 colors=dict(p.m_Colors);floats=dict(p.m_Floats)
 envs={k:v for k,v in p.m_TexEnvs if v.m_Texture.path_id}
 def slot(*names):
    for k in names:
        if k not in envs:continue
        t=ref(o.assets_file,envs[k].m_Texture)
        texs.setdefault(t,set()).add(k)
        return t
    return ''
 main=slot('_MainTex','_BaseMap','_BaseColorMap')
 color=next((rgba(colors[t]) for t in ['_Color','_BaseColor'] if t in colors),[1,1,1,1])
 if color[3]<=0:color[3]=1
 tr=envs.get('_MainTex') or envs.get('_BaseMap')
 uv=[tr.m_Scale.x,tr.m_Scale.y,tr.m_Offset.x,tr.m_Offset.y] if tr else [1,1,0,0]
 cut=max(.025,min(.85,floats.get('_Cutoff',.25)))
 mask=slot('_AlphaMask')
 mats.append(dict(id=id,name=m.m_Name,baseTex=main,bump=slot('_BumpMap','_Bump2ndMap'),alpha=mask,metal=slot('_MetallicGlossMap'),emit=slot('_EmissionMap'),color=color,uv=uv,cut=cut,maskMode=int(floats.get('_AlphaMaskMode',1 if mask else 0)),metallic=floats.get('_Metallic',0),gloss=floats.get('_Glossiness',floats.get('_Smoothness',.25)),emission=rgba(colors['_EmissionColor']) if '_EmissionColor' in colors else [0,0,0,0],queue=m.m_CustomRenderQueue,transparent=floats.get('_TransparentMode',0)==2))
dump('materials',mats)
save('materials',['材质引用','材质名','主贴图','法线','遮罩','金属','自发光'],[[m[k] for k in ['id','name','baseTex','bump','alpha','metal','emit']] for m in mats])
images=[];evidence=[]
def rkey(t):
 z=lookup(t).read().m_StreamData
 return z.path,z.offset
with (pack/'textures.rxb').open('wb') as fout:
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
    assert fmt in [4,10,12,25,27],(t,fmt)
    expected=0
    for j in range(mip):
        w=max(1,a.m_Width>>j);h=max(1,a.m_Height>>j)
        expected+=w*h*4 if fmt==4 else ((w+3)//4)*((h+3)//4)*(8 if fmt==10 else 16)
    assert len(raw)>=expected,(t,fmt,len(raw),expected)
    raw=raw[:expected]
    assert shutil.disk_usage(pack).free>400*1024**2,'disk space'
    stream=zlib.compressobj(2,zlib.DEFLATED,-15)
    payload=stream.compress(raw)+stream.flush()
    assert zlib.decompress(payload,-15)==raw
    images.append(dict(id=t,name=a.m_Name,width=a.m_Width,height=a.m_Height,format=fmt,mips=mip,linear=a.m_ColorSpace==0,offset=fout.tell(),length=len(payload),size=len(raw)))
    evidence.append([t,a.m_Name,a.m_Width,a.m_Height,a.m_TextureFormat,fmt,mip,'/'.join(sorted(texs[t])),z.path,z.offset,len(src),hashlib.sha256(src).hexdigest(),fout.tell(),len(payload)])
    fout.write(payload)
dump('textures',images)
(pack/'look.json').write_text(json.dumps(dict(materials=mats,textures=images),ensure_ascii=False,separators=(',',':')),encoding='utf8')
save('textures',['贴图引用','名称','宽','高','源格式','运行格式','层数','槽位','来源文件','源偏移','源长度','源SHA256','包偏移','压缩后长度'],evidence)
print('texture done',len(images),len(mats))
