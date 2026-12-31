"""Assemble the named slots. Original uncut clothing stays in its existing pack."""
from model import *
from build import recipe, designs, items, build
import shutil, collections
target=A/'StreamingAssets/Atelier'
def load(p):return json.loads(p.read_bytes())
def readpart(folder,mesh):
    key=mesh['id']
    panel=next(a for a in load(folder/'Appearance/follow.json')['parts'] if a['id']==key)
    with open(folder/'meshes.rxb','rb') as f:
        f.seek(mesh['offset']);raw=io.BytesIO(f.read(mesh['length']))
    def integer(f):return struct.unpack('<i',f.read(4))[0]
    def array(f,fmt,n,d):return np.frombuffer(f.read(np.dtype(fmt).itemsize*n*d),fmt).reshape(n,d).astype(float)
    count=integer(raw);assert count==panel['n']
    raw.seek(count*12,1);uv=array(raw,'<f4',count,2)
    raw.seek(count*20,1)
    faces=[array(raw,'<i4',integer(raw)//3,3).astype(int) for _ in range(integer(raw))]
    assert raw.tell()==mesh['length'] and len(faces)==len(mesh['mats'])
    with open(folder/'Appearance/follow.rxb','rb') as f:
        f.seek(panel['offset'])
        x=array(f,'<f4',count,3);bi=array(f,'u1',count,4).astype(int);bw=array(f,'<f4',count,4)
        nor=array(f,'<i2',count,3)/32767
        fields=[]
        while f.tell()<panel['end']:
            nn=integer(f);ids=array(f,'<i4',nn,1).ravel().astype(int)
            d=np.zeros_like(x);d[ids]=array(f,'<f4',nn,3);fields.append(d)
        assert f.tell()==panel['end']
    return np.hstack([x,uv,nor,bi,bw,*fields]),faces

def crop(data,faces,z,top):
    # Both sides use identical edge ordering, UVs, normals, morphs and weights.
    dist=(data[:,2]-z)*(1 if top else -1)
    cut={};added=[]
    def middle(i,j):
        if dist[i]==0:return i
        if dist[j]==0:return j
        i,j=sorted((i,j))
        if (i,j) not in cut:
            p,q=data[i],data[j]
            u=dist[i]/(dist[i]-dist[j])
            r=p*(1-u)+q*u
            weights=np.bincount(np.r_[p[8:12],q[8:12]].astype(int),np.r_[p[12:16]*(1-u),q[12:16]*u],minlength=78)
            ids=np.argsort(-weights)[:4];r[8:12]=ids;r[12:16]=weights[ids]/weights[ids].sum()
            r[2]=z
            cut[i,j]=len(data)+len(added);added.append(r)
        return cut[i,j]
    result=[]
    for tr in faces:
        d=dist[tr]
        triangles=[tr[d.min(1)>=0]]
        for face in tr[(d.min(1)<0)&(d.max(1)>0)]:
            polygon=[]
            for a,b in zip(face,np.roll(face,-1)):
                if dist[a]>=0:polygon.append(a)
                if dist[a]*dist[b]<0:polygon.append(middle(a,b))
            triangles.append(np.array([[polygon[0],polygon[j],polygon[j+1]] for j in range(1,len(polygon)-1)],int).reshape(-1,3))
        result.append(np.vstack(triangles))
    if added:data=np.vstack([data,added])
    keep=np.unique(np.vstack(result))
    if not len(keep):return None
    return data[keep],[np.searchsorted(keep,t) for t in result]

def store(key,block,record):
    data,faces=block
    x=data[:,:3];uv=data[:,3:5];nn=unit(data[:,5:8]);bi=data[:,8:12];bw=data[:,12:16]
    offset=stream.tell()
    def write(f,a,fmt):f.write(a.astype(fmt).tobytes())
    def number(f,n):f.write(struct.pack('<i',n))
    number(stream,len(x))
    for a,fmt in [(x,'<f4'),(uv,'<f4'),(bi,'u1'),(bw,'<f4')]:write(stream,a,fmt)
    number(stream,len(faces))
    for t in faces:number(stream,t.size);write(stream,t,'<i4')
    record.update(offset=offset,length=stream.tell()-offset)
    begin=fit.tell()
    for a,fmt in [(x,'<f4'),(bi,'u1'),(bw,'<f4'),(np.rint(nn*32767),'<i2')]:write(fit,a,fmt)
    for j in range(16,data.shape[1],3):
        delta=data[:,j:j+3];used=np.flatnonzero(norm(delta)>0)
        number(fit,len(used));write(fit,used,'<i4');write(fit,delta[used],'<f4')
    geometry.append(dict(id=key,n=len(x),fit=-1,native=-1,player=-1))
    panels.append(dict(id=key,n=len(x),offset=begin,end=fit.tell()))

if __name__=='__main__':
    if (target/'catalog.json').exists() and any(i['key'].startswith('atelier-new') for i in load(target/'catalog.json')['items']):
        raise SystemExit('This legacy generator covers 14 looks only. See additions/append.py for the extended pack.')
    build()
    target.mkdir(exist_ok=True)
    for f in out.rglob('*'):
        dst=target/f.relative_to(out)
        if f.is_dir():dst.mkdir(exist_ok=True)
        elif f.name not in ('meshes.rxb','follow.rxb','geometry.json','follow.json','catalog.json','looks.json'):
            shutil.copyfile(f,dst)
    shutil.copyfile(str(out)+'.meta',str(target)+'.meta')
    catalog=load(out/'catalog.json')
    items['Atelier']={it['key']:it for it in catalog['items']}
    meshes={}
    for d in items:
        src=catalog if d=='Atelier' else cat(d)
        rows=list(src['meshes'])
        if d=='HypnoWorker':rows+=cat('HypnoWorker/Shop')['meshes']
        meshes[d]={r['id']:r for r in rows}
    stream=io.BytesIO();fit=io.BytesIO();geometry=[];panels=[]
    catalog.update(items=[],meshes=[])
    index=[];seams=[];audit=[]
    slotnames={'Shirt':'上衣','Skirt':'下装','Stockings':'丝袜','Shoes':'鞋履','Accessory':'配饰','Headband':'头饰','Gloves':'手套'}
    for no,look in enumerate(load(out/'looks.json')['looks'],1):
        title='%02d · '%no+look['title']
        parts=look['parts']
        extra={5:'RStockings3:2',6:'RStockings0:2',7:'RStockings0:3'}
        if no in extra:parts+=recipe(extra[no])
        byslot=collections.defaultdict(list)
        changes=collections.defaultdict(list)
        optional=set()
        for entry in parts:
            source=entry['source'];original=items[source][entry['key']]
            alt=next((v for v in original['variants'] if v['name']==entry['variant']),None)
            for mid in original['parts']:
                mesh=meshes[source][mid]
                mats=list(mesh['mats'])
                if alt:
                    for ch in alt['changes']:
                        if ch['part']==mid:mats[ch['index']]=ch['mat']
                slot=original['slot']
                if slot=='Bra':slot='Shirt'
                if slot=='Underwear':slot='Skirt'
                if mid=='13199':slot='Shoes'
                if mid=='r452207':slot='Shirt'
                if mid=='r452122' or 'glove' in original['name'].lower():slot='Gloves'
                if slot=='Stockings' and no in extra:optional.add(slot)
                blocks={slot:None}
                if source=='Atelier' or slot=='Outfit':
                    folder=out if source=='Atelier' else A/'StreamingAssets'/source
                    block=readpart(folder,mesh)
                    if source=='Atelier' and no in (1,5,11,12):
                        blocks={'Shirt':block}
                    elif source=='Atelier' and no in (2,4,7,8,9):
                        blocks={'Skirt':block}
                    else:
                        z=.930 if source=='Atelier' else {1:.847,5:.847,11:.838,12:.838,14:.838}[no]
                        top=crop(*block,z,True);bottom=crop(*block,z,False)
                        blocks={'Shirt':top,'Skirt':bottom}
                        if top is not None and bottom is not None:
                            seam=lambda b:b[0][b[0][:,2]==z].astype('<f4')
                            assert np.array_equal(seam(top),seam(bottom))
                            seams.append([no,mid,z,len(seam(top))])
                        if mid=='r451470':
                            blocks['Skirt']=crop(*bottom,.578,True)
                            blocks['Stockings']=crop(*bottom,.578,False)
                            seam=lambda b:b[0][b[0][:,2]==.578].astype('<f4')
                            assert np.array_equal(seam(blocks['Skirt']),seam(blocks['Stockings']))
                            seams.append([no,mid,.578,len(seam(blocks['Skirt']))])
                        blocks={s:b for s,b in blocks.items() if b is not None}
                    def area(b):
                        x=b[0][np.vstack(b[1]),:3]
                        return norm(np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0])).sum()/2
                    assert abs(area(block)-sum(map(area,blocks.values())))<1e-8
                for s,b in blocks.items():
                    key='a%02d-%s-%d'%(no,s,len(byslot[s]))
                    record=dict(id=key,mats=mats,supplier=source,original=mid if b is None else '',tint=entry['tint'])
                    if b is not None:store(key,b,record)
                    catalog['meshes'].append(record)
                    byslot[s].append(key)
                    for j,mat in enumerate(mats):audit.append([no,s,key,source,entry['key'],mid,j,mat,entry['variant'],entry['tint'],original.get('gate','')])
                    for v in original['variants']:
                        if v['name']==entry['variant']:continue
                        ids=mesh['mats'].copy()
                        for ch in v['changes']:
                            if ch['part']==mid:ids[ch['index']]=ch['mat']
                        if ids!=mats:changes[s].append((v['name'],[dict(part=key,index=j,mat=mat) for j,mat in enumerate(ids)]))
        assert {'Shirt','Skirt','Stockings'}<=byslot.keys()
        kit=[];kitcolors=collections.defaultdict(list)
        for s,ids in byslot.items():
            variants=collections.defaultdict(list)
            for label,rows in changes[s]:
                variants[label]+=rows
                if s not in optional and label in ('墨黑','珍珠白','蔷薇红'):kitcolors[label]+=rows
            if s not in optional:kit+=ids
            key='atelier-%02d-'%no+s
            caption=title+' · '+slotnames[s]+('（选配）' if s in optional else '')
            catalog['items'].append(dict(key=key,name=caption,parts=ids,group=slotnames[s],slot=s,actions=[],variants=[dict(name=k,changes=v) for k,v in variants.items()],
                shop='情趣衣柜 · 独立穿搭',gate='本地试穿 · 不写存档'))
            index.append([key,caption,s,'选配' if s in optional else '随套装',','.join(ids)])
        catalog['items'].append(dict(key='atelier-%02d'%no,name=title,slot='Set',group='套装',parts=kit,actions=[],
            variants=[dict(name='衣饰 · '+k,changes=v) for k,v in kitcolors.items()],shop='情趣衣柜 · 参考款',gate='可分件替换 · 仅预览'))
    dump(target/'catalog.json',catalog)
    dump(target/'looks.json',dict(looks=[dict(key=s['key'],title=s['name'],pieces=[
        dict(key=i['key'],slot=i['slot'],optional=not set(i['parts']).intersection(s['parts']))
        for i in catalog['items'] if i['key'].startswith(s['key']+'-')])
        for s in catalog['items'] if s['slot']=='Set']))
    dump(target/'Appearance/geometry.json',dict(parts=geometry))
    dump(target/'Appearance/follow.json',dict(parts=panels,baseline=load(out/'Appearance/follow.json')['baseline']))
    (target/'meshes.rxb').write_bytes(stream.getvalue());(target/'Appearance/follow.rxb').write_bytes(fit.getvalue())
    for filename,headers,rows in [('衣柜.csv','键 名称 部位 套装状态 网格',index),('分件.csv','编号 网格 切分高度 接缝点',seams),('逐槽.csv','编号 部位 新网格 来源 原物件 原网格 槽 材质 配色 叠色 条件',audit)]:
        with (here/filename).open('w',encoding='utf-8-sig',newline='') as f:
            writer=csv.writer(f);writer.writerow(headers.split());writer.writerows(rows)
    print(collections.Counter(i['slot'] for i in catalog['items']),len(panels),len(audit))
