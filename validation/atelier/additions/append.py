"""Rebuild additions against a pinned copy of the original fourteen looks."""
from styles import *
from fitted import Fitted
from boots import fishnet,footwear,knee_weights,Legwear
from copy import deepcopy
import build, pack, shutil, hashlib, collections
from build import recipe,items
from pack import load, target
folder=here/'additions'
base=folder/'before/Atelier'
stage=folder/'stage'
def table(path):return list(csv.reader(path.open(encoding='utf-8-sig',newline='')))
def export(name,rows):
    with (folder/name).open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
catalog=load(base/'catalog.json')
book=load(base/'looks.json')
follow=load(base/'Appearance/follow.json')
geo=load(base/'Appearance/geometry.json')
build.catalog=catalog
build.library=load(base/'Urp/materials.json')
build.profiles=load(base/'Appearance/profiles.json')
pack.geometry=geo['parts'];pack.panels=follow['parts']
src={}
for name in set(build.sources.values()):
    data=cat(name)['meshes']
    if name=='HypnoWorker':data+=cat(name+'/Shop')['meshes']
    src[name]={p['id']:p for p in data}
slots={'Shirt':'上衣','Skirt':'下装','Stockings':'丝袜','Shoes':'鞋履','Accessory':'配饰','Gloves':'手套'}
au=[];members=[];orig=[];material=[];metrics=[]
swatches={'墨黑':'161520 423648 c2a774 201b28','月白':'fff9f5 e1d6db c5aa80 fff5f1','酒红':'9c1729 410f23 d8b178 751729'}
def register(no):
    name,spec,palette=styles[no]
    title='新款 %02d · '%no+name
    prefix='atelier-new%02d'%no
    pieces=collections.defaultdict(list)
    changes=collections.defaultdict(lambda:collections.defaultdict(list))
    for slot,fn in [('Shirt',chest),('Skirt',lower),('Stockings',legwear),('Shoes',footwear)]:
        g=Fitted() if no in (14,16) and slot=='Shirt' else Cloth()
        if no==17:g=Legwear()
        if no==17 and slot=='Stockings':fishnet(g)
        else:fn(g,no)
        if not g.count:continue
        block,roles=g.finish()
        if no==17:knee_weights(block[0])
        key=prefix+'-'+slot+'-panel'
        def color(p,j):
            if no==17 and slot=='Shoes':
                # Keep the boot black to match the linked black shoes, vary the inlay only.
                accent={palette:'a71a32',swatches['墨黑']:'17141a',swatches['月白']:'eee3db',swatches['酒红']:'6d1025'}
                return build.swatch(accent[p] if j==3 else palette.split()[j],1 if j==3 else j,False)
            mat=build.swatch(p.split()[j],j if j!=3 else 0,j==3)
            if j!=3 or no not in (14,16):return mat
            # 0.48 sheer fabric is below the shader's 0.5 default clip threshold.
            # Isolate these profiles from legacy garments sharing the same swatch.
            ident=mat+'-veil'
            for rows in (catalog['materials'],build.profiles['profiles'],build.library['profiles']):
                if any(r['id']==ident for r in rows):continue
                row=deepcopy(next(r for r in rows if r['id']==mat))
                row['id']=ident
                if 'name' in row:row['name']=ident
                if 'numbers' in row:row['numbers']+= [dict(key='_Cutoff',value=.002),dict(key='_AlphaMaskMode',value=0)]
                rows.append(row)
            return ident
        def colors(p):
            return [color(p,j) for j in roles]
        mats=colors(palette)
        r=dict(id=key,mats=mats,supplier='Atelier',original='',tint='')
        pack.store(key,block,r)
        catalog['meshes'].append(r)
        pieces[slot].append(key)
        variants={label:colors(p) for label,p in swatches.items()}
        for j,mat in enumerate(mats):
            for label,ids in variants.items():
                changes[slot][label].append(dict(part=key,index=j,mat=ids[j]))
            au.append([no,slot,key,'Atelier',prefix+'-'+slot,key,j,mat,'','', '本地新建 · 仅试穿'])
            material.append([key,title,j,mat,*[ids[j] for ids in variants.values()]])
        metrics.append([no,slot,key,len(block[0]),sum(len(t) for t in block[1]),len(roles)])
        orig.append([no,title,'Atelier',prefix+'-'+slot,slots[slot],'','','','本地新建 · 无购买或事件',key])
    for e in recipe(spec):
        supplier=e['source']
        item=items[supplier][e['key']]
        slot=item['slot']
        if 'glove' in item['name'].lower():slot='Gloves'
        chosen=next((v for v in item['variants'] if v['name']==e['variant']),None)
        assert chosen and slot in slots and slot not in ('Shirt','Skirt')
        orig.append([no,title,supplier,e['key'],item['name'],e['variant'],'',item['shop'],item['gate'],','.join(item['parts'])])
        for mid in item['parts']:
            key=prefix+'-'+slot+'-'+mid
            m=src[supplier][mid]
            def values(variant):
                result=m['mats'].copy()
                for change in variant['changes']:
                    if change['part']==mid:result[change['index']]=change['mat']
                return result
            mats=values(chosen)
            r=dict(id=key,mats=mats,supplier=supplier,original=mid,tint='')
            catalog['meshes'].append(r);pieces[slot].append(key)
            for j,mat in enumerate(mats):au.append([no,slot,key,supplier,e['key'],mid,j,mat,e['variant'],'',item['gate']])
            for variant in item['variants']:
                if variant==chosen:continue
                for j,mat in enumerate(values(variant)):
                    changes[slot][variant['name']].append(dict(part=key,index=j,mat=mat))
    if no==17:assert set(pieces)=={'Stockings','Shoes'}
    else:assert all(k in pieces for k in ('Shirt','Skirt','Stockings'))
    kit=[];kitcolors=collections.defaultdict(list);refs=[]
    for slot,ids in pieces.items():
        key=prefix+'-'+slot
        refs.append(dict(key=key,slot=slot,optional=False))
        caption=title+' · '+slots[slot]
        if no==17:caption='新款 17 · '+{'Stockings':'黑色菱格网袜','Shoes':'红边系带过膝深筒靴'}[slot]
        variants=[]
        for label,rows in changes[slot].items():
            variants.append(dict(name=label,changes=rows))
            if label in swatches:kitcolors[label]+=rows
        catalog['items'].append(dict(key=key,name=caption,parts=ids,group=slots[slot],slot=slot,actions=[],variants=variants,shop='新款 · 独立穿搭',gate='仅供本地试穿'))
        members.append([key,caption,slot,'随套装',','.join(ids)])
        kit.extend(ids)
    catalog['items'].append(dict(key=prefix,name=title,slot='Set',group='套装',parts=kit,actions=[],
        variants=[dict(name='衣片 · '+k,changes=rows) for k,rows in kitcolors.items()],shop='新款 · 含配套丝袜',
        gate='菱格网袜与深筒靴 · 只替换鞋袜' if no==17 else '上衣、下装及丝袜可单独替换'))
    book['looks'].append(dict(key=prefix,title=title,pieces=refs))
    print(title,[(k,len(v)) for k,v in pieces.items()],flush=True)
def run():
    shutil.copytree(base,stage,dirs_exist_ok=True)
    with (stage/'meshes.rxb').open('ab') as stream,(stage/'Appearance/follow.rxb').open('ab') as fit:
        pack.stream=stream;pack.fit=fit
        for no in styles:register(no)
    for path,obj in [('catalog.json',catalog),('looks.json',book),('Appearance/follow.json',follow),('Appearance/geometry.json',geo),('Urp/materials.json',build.library),('Appearance/profiles.json',build.profiles)]:
        dump(stage/path,obj)
    for key,rows in [('逐槽.csv',au),('衣柜.csv',members),('组合.csv',orig),('材质.csv',material)]:
        old=table(folder/'before'/key);export(key,old+rows)
    export('panels.csv',[['style','slot','part','vertices','triangles','submeshes']]+metrics)
    print(len(catalog['items']),len(catalog['meshes']),len(au),len(members),len(metrics))
if __name__=='__main__':run()
