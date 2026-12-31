"""Produce GearLab data only. Run from the project root using python -B -X utf8."""
from model import *

# Rows follow the supplied sheet. A swatch is the item variant's one-based index.
designs=[
("墨兰旗袍","盘扣立领腰封","201d28 544358 d1ac77","H191109:1 H191329:1 H189202:1 H192583:1 H188639:1"),
("绯白和风","双结菱纹褶裙","ad2031 fff7ed d6a156","S188433:2 S190960:2 RStockings0:2 Lwhite-dragon-kimono-13199"),
("奶霜花边","波浪边颈圈与腰带","28252c fcefe7 e0ab7a","Npart2027_0 Npart2027_1 RStockings0:1 S190011:4"),
("夜宴女仆","双层荷叶围裙","1b1820 f4ece9 d8b3a0","S189404:1 S190900:1 S189588:1 H192316 S190982:4 S190011:1"),
("深海连体","海军蓝斜纹束腰","1b2345 344272 b9c9d9","H192520:3@273161 RShoes3"),
("雾粉薄纱","开襟侧摆与颈带","fff3ee f4bfcc e8c699","S188433:2@ffe0e7 S190960:2@ffe0e7 H189550:1"),
("朱砂环扣","交叉环扣吊带","c52239 f8ede8 ddb168","S188217:2 S190162:2 RShoes0:2"),
("黑缎束身","系带束腰与双吊带","211d25 473646 b98570","Tpart8919 Tpart8951 RStockings0:1 RShoes4:1"),
("夜巡制服","尖角双扣束腰","211e30 4a435b c5baca","Npart2029_0 Npart2029_4 Npart2009_2 RAccessory34:1 Npart2029_2 RShoes9:1"),
("黑曜十字","银边十字垂片","181623 423c51 d3ccca","H189976:1 H189493 H189767:1 H189265:1 H188415:1 H188350:1"),
("月白兔装","贝壳边缎面束衣","fff7f2 f3d8dc dcb787","H189393:2 H190517:2 H191836:2 H192602:2 RStockings0:2 H188866:2"),
("午夜兔装","菱格缎带胸腰封","1f1b26 55495e c0bac9","H189393:1 H190517:1 H191836:1 H192602:1 Npart2009_4 RShoes9:1"),
("红结缎带","双结细带与领圈","231b29 be203c e0c1ab","S188217:1 S190162:1 RStockings3:1 H188639:1"),
("烟黑连体","立领与交叉细腰链","25222e 433e50 a39aa6","ROutfit14:1 RShoes4:1")
]
sources=dict(H="HypnoWorker",S="HypnoWorker",L="LoveRoom",R="Roxanne",N="NTRMaster",T="LoveHotel")
items={}
for name in set(sources.values()):
    data=cat(name)
    if name=='HypnoWorker':data['items']+=cat('HypnoWorker/Shop')['items']
    items[name]={x['key']:x for x in data['items']}
def recipe(spec):
    rows=[]
    for code in spec.split():
        source=sources[code[0]]
        key,_,tone=code[1:].partition('@')
        key,_,col=key.partition(':')
        key={'S':'hw_','H':'piece_'}.get(code[0],'')+key
        item=items[source][key]
        index=int(col or '0')
        assert index<=len(item.get('variants') or []),(code,key)
        rows.append(dict(source=source,key=key,variant=item['variants'][index-1]['name'] if index else '',tint='#'+tone if tone else ''))
    return rows
catalog=dict(bones=bones,items=[],meshes=[],materials=[],textures=[],animations=[],roles=[])
library=dict(profiles=[],textures=[])
profiles=dict(profiles=[],textures=[])
geometry=dict(parts=[])
follow=dict(parts=[],baseline=[float(preset()[list(m).index(k)]*100) for k in ['Breast_big','Basis.001','Foot_hill']])
def swatch(color,role,thin):
    rgb=[x/255 for x in bytes.fromhex(color)]+[.48 if thin else 1.]
    mat='thread-'+color+str(role)+str(int(thin))
    if any(x['id']==mat for x in catalog['materials']):return mat
    gloss=[.32,.5,.75][role]
    queue=3000 if thin else 2000
    catalog['materials'].append(dict(id=mat,name=mat,color=rgb,gloss=gloss,metallic=.58 if role==2 else 0,transparent=thin,queue=queue,uv=[1,1,0,0],baseTex='',bump='',alpha='',metal='',emit=''))
    params={'_Cull':0,'_ZWrite':0 if thin else 1,'_UseShadow':1,'_ShadowStrength':.55,'_Smoothness':gloss,
            '_UseReflection':1,'_Metallic':.58 if role==2 else 0,'_OutlineWidth':.008,'_UseRim':1,'_RimColorPower':.12}
    library['profiles'].append(dict(id=mat,shader='Hidden/lilToonTransparent' if thin else 'lilToon',queue=queue,
        numbers=[dict(key=k,value=v) for k,v in params.items()],colors=[dict(key='_Color',value=rgb)],maps=[],disabled=[],keywords=[]))
    profiles['profiles'].append(dict(id=mat,cloth=role!=2,mode=2 if thin else 0,cull=0,write=0 if thin else 1,values=[dict(key='_Color',value=rgb)],maps=[]))
    return mat
# Smooth weights from the nearest eight reference samples, restricted to the garment region.
def skin(x):
    ind=np.empty((len(x),4),np.uint8);weights=np.empty((len(x),4),np.float32)
    ids=np.empty((len(x),8),int);blend=np.empty((len(x),8))
    chunks=np.floor(x[:,2]*40)
    for h in np.unique(chunks):
        pool=np.flatnonzero((abs(v[:,2]-(h+.5)/40)<.055)&(abs(v[:,0])<.16))
        rows=np.flatnonzero(chunks==h)
        for start in range(0,len(rows),384):
            ii=rows[start:start+384]
            d=sum((x[ii,j,None]-v[pool,j][None,:])**2 for j in range(3))
            k=np.argpartition(d,7,axis=1)[:,:8]
            ids[ii]=pool[k]
            blend[ii]=(np.take_along_axis(d,k,axis=1)+.00004)**-1.5
    blend/=blend.sum(1,keepdims=True)
    raw=np.zeros((len(x),len(bones)))
    np.add.at(raw,(np.arange(len(x))[:,None,None],ix[ids]),w[ids]*blend[:,:,None])
    ind[:]=np.argsort(-raw,axis=1)[:,:4]
    weights[:]=np.take_along_axis(raw,ind,axis=1)
    weights/=weights.sum(1,keepdims=True)
    deltas=[np.einsum('ij,ijk->ik',blend,m[name][ids]) for name in ('Breast_big','Basis.001')]
    return ind,weights,deltas

def build():
    book=[]; inventory=[]; materials=[];variants=[]
    with (out/'meshes.rxb').open('wb') as stream,(app/'follow.rxb').open('wb') as fit:
        for number,(title,name,palette,spec) in enumerate(designs,1):
            key='atelier-%02d'%number
            parts=recipe(spec)
            parts.append(dict(source='Atelier',key=key,variant='',tint=''))
            book.append(dict(title=title,parts=parts))
            thin=number==6
            colors=[swatch(col,j,thin and j==0) for j,col in enumerate(palette.split())]
            alts=[]
            for label,scheme in [('墨黑','1f1c26 443e55 b8afc4'),('珍珠白','fff7ee e4cedc d7ab74'),('蔷薇红','a52239 491f32 e1c88a')]:
                changes=[dict(part=key,index=j,mat=swatch(col,j,thin and j==0)) for j,col in enumerate(scheme.split())]
                alts.append(dict(name=label,changes=changes))
            catalog['items'].append(dict(key=key,name='%02d · %s'%(number,name),slot='AtelierTrim',group='配饰',parts=[key],
                gate='本地新制衣片 · 仅预览',shop='',actions=[],variants=alts))
            x,uv,tr,nn=pattern(number)
            ids,weights,deltas=skin(x)
            start=stream.tell()
            stream.write(struct.pack('<i',len(x)))
            for a,fmt in ((x,'<f4'),(uv,'<f4'),(ids,'u1'),(weights,'<f4')):stream.write(a.astype(fmt).tobytes())
            stream.write(struct.pack('<i',len(tr)))
            for t in tr:
                stream.write(struct.pack('<i',t.size));stream.write(t.astype('<i4').tobytes())
            catalog['meshes'].append(dict(id=key,mats=colors,offset=start,length=stream.tell()-start))
            geometry['parts'].append(dict(id=key,n=len(x),native=-1,player=-1,fit=-1))
            offset=fit.tell()
            for a,fmt in ((x,'<f4'),(ids,'u1'),(weights,'<f4'),(np.round(nn*32767),'<i2')):fit.write(a.astype(fmt).tobytes())
            for delta in deltas:
                chosen=np.flatnonzero(norm(delta)>1e-6)
                fit.write(struct.pack('<i',len(chosen)));fit.write(chosen.astype('<i4').tobytes());fit.write(delta[chosen].astype('<f4').tobytes())
            follow['parts'].append(dict(id=key,n=len(x),offset=offset,end=fit.tell()))
            for part in parts:
                item=catalog['items'][-1] if part['source']=='Atelier' else items[part['source']][part['key']]
                inventory.append([number,title,part['source'],part['key'],item['name'],part['variant'],part['tint'],item.get('shop'),item.get('gate'),','.join(item['parts'])])
            for j,color in enumerate(colors):
                materials.append([key,name,j,color,*[a['changes'][j]['mat'] for a in alts]])
            print(key,title,len(x),sum(len(t) for t in tr),flush=True)
    dump(out/'looks.json',dict(looks=book));dump(out/'catalog.json',catalog)
    dump(app/'geometry.json',geometry);dump(app/'follow.json',follow);dump(app/'profiles.json',profiles)
    dump(urp/'materials.json',library)
    for path in [out,*out.rglob('*')]:
        if path.suffix=='.meta':continue
        meta=Path(str(path)+'.meta')
        if meta.exists():continue
        guid=uuid.uuid5(uuid.NAMESPACE_URL,'manaka/atelier/'+(A/'StreamingAssets/Atelier'/path.relative_to(out)).relative_to(A).as_posix()).hex
        meta.write_text('fileFormatVersion: 2\nguid: '+guid+'\n'+('folderAsset: yes\n' if path.is_dir() else '')+'DefaultImporter:\n  externalObjects: {}\n  userData:\n  assetBundleName:\n  assetBundleVariant:\n',encoding='utf8')
    for filename,headers,rows in [('组合.csv','编号 款式 来源 键 名称 配色 叠色 商店 获取条件 网格',inventory),('材质.csv','部件 名称 槽 默认 墨黑 珍珠白 蔷薇红',materials)]:
        with (here/filename).open('w',encoding='utf-8-sig',newline='') as f:
            writer=csv.writer(f);writer.writerow(headers.split());writer.writerows(rows)
if __name__=='__main__':build()
