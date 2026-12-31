from sm_frames import *
from sm_warp import warp,source,target,sm,srcnames
import csv,math
sandbox=Path('validation/BindProbe')
src=sandbox/'Assets/Resources/MissionsPlus'
geo=sandbox/'MissionsGeometry'
geo.mkdir(exist_ok=True)
(src/'Textures').mkdir(exist_ok=True)
catalog={x['内部ID']:x for x in load('衣柜') if x['内部ID']}
existing=dict(Eyo_Shirt='Shirt',Eyo_Skirt='Skirt',Eyo_Bra='Bra',Eyo_Panty='Panty',Eyo_Shoes='Shoes',Eyo_Stocking='Socks',Eyo_Jacket='Jacket')
def transformID(key):
    return key.split(':')[0]+':'+str(objects[key].read().m_Component[0].component.path_id)
@lru_cache(None)
def tref(k):
    obj=objects[k].read()
    return obj.m_GameObject.read().m_Name,k.split(':')[0]+':'+str(obj.m_Father.path_id)
def renderer(x):
    return next(objects[k].read() for k in x['渲染组件'].split(' | ') if objects[k].type.name in ('MeshRenderer','SkinnedMeshRenderer'))
def origin_for(tid):
    while not tid.endswith(':0'):
        nm,parent=tref(tid)
        if nm in srcnames:
            return np.linalg.inv(sm[srcnames.index(nm)])@np.linalg.inv(world(tid))
        tid=parent
    return ref
def bind(m,r,x):
    if not m.m_BindPose:
        tid=transformID(x['节点ID'])
        return origin_for(tid)@world(tid)
    bm=np.array([[getattr(b,f'e{i}{j}') for i in range(4) for j in range(4)] for b in m.m_BindPose],dtype=float).reshape(-1,4,4)
    bones=[p.read().m_GameObject.read().m_Name if p.path_id else '' for p in r.m_Bones]
    for nm in ('Hips','Spine','Chest','Neck','Head','UpperLeg_L','UpperArm_L','Hand_L','Foot_L'):
        if nm in bones:return np.linalg.inv(sm[srcnames.index(nm)])@bm[bones.index(nm)]
    k=x['节点ID'].split(':')[0]+':'+str(r.m_Bones[0].path_id)
    return origin_for(k)@world(k)@bm[0]
def items():
    for x in entries:
        cat=x['分类']; key=x['节点ID']
        if cat not in ('穿戴','兔装附加节点','泳装附加节点','其他未绑定','特殊道具','手机','手持','掉落','头发与发饰'):continue
        if cat=='穿戴' and x['角色标识'] in existing:continue
        if not x['模型文件']:continue
        go,t,m,h=row_data(x)
        r=renderer(x)
        v=np.array(h.m_Vertices)
        if cat in ('穿戴','兔装附加节点','泳装附加节点','其他未绑定','头发与发饰'):
            mat=bind(m,r,x)
            pos=warp(trans(mat,v)*100)
        elif cat in ('手机','特殊道具') and key.startswith('level2') and key!='level2:3474':
            tid=transformID(key)
            pos=warp(trans(origin_for(tid)@world(tid),v)*100)
        else:
            pos=trans(frame(key),v)
        yield x,m,r,h,pos
materials=defaultdict(dict)
for line in load('材质引用'):
    if line['贴图文件']:materials[line['材质ID']][line['槽名']]=line['贴图文件']
def texture(path):
    if not path:return ''
    p=base/'analysis'/path
    assert p.is_file()
    q=src/'Textures'/p.name
    if not q.exists():shutil.copyfile(p,q)
    assert q.read_bytes()==p.read_bytes()
    return p.name
def mat(key):
    o=objects[key].read()
    m=materials[key]
    props=o.m_SavedProperties
    colors=dict(props.m_Colors)
    col=colors.get('_BaseColor') or colors.get('_Color')
    tex=next((m[k] for k in ('_MainTex','_BaseMap','_BaseColorMap') if k in m),'')
    return dict(id=key,label=o.m_Name,tex=texture(tex),path=tex,color=[col.r,col.g,col.b,col.a] if col else [1,1,1,1])
def category(n):
    for a,ls in [('上装',['上装','外套']),('下装',['裙装','裤装']),('鞋袜',['鞋靴','袜类','吊袜带']),('内衣',['胸衣','内裤']),('泳装浴衣',['连体泳衣','泳装','浴用穿戴'])]:
        if n in ls:return a
    return '配饰'
def main():
    records=[]
    mats={}
    for x,m,r,h,p in items():
        k=x['节点ID'];cat=x['分类'];code=x['角色标识'] or k; label=x['对应物件']
        name='P'+k.replace('sharedassets2.assets:','S').replace('level2:','L')
        kind='wear';joint=''; info=catalog.get(code,{})
        section=category(info.get('分类'))
        if cat=='穿戴':
            if info['分类'] in ('眼饰','帽子','发饰','面饰'):joint='Head'
            if info['分类']=='背饰':joint='Chest'
        elif cat in ('手持','掉落'):
            kind='hold' if cat=='手持' else 'drop'
            section=cat
        elif cat in ('特殊道具','手机'):
            section='道具'
            if k in ('level2:3474','sharedassets2.assets:805'):
                kind='prop'
            else:
                joint='Hips' if k=='level2:3388' else 'Hand_R'
            label={'level2:3196':'手持道具','level2:3388':'振动道具','level2:922':'手持手机','level2:3474':'手机模型','sharedassets2.assets:805':'放置道具'}[k]
        elif cat=='头发与发饰':section='发型发饰';joint='Head'
        else:
            section={'兔装附加节点':'兔装','泳装附加节点':'泳装附加','其他未绑定':'其他节点'}[cat]
            if 'Head' in x['节点路径'] or 'Headband' in label:joint='Head'
        ids=re.findall(r'\[([a-zA-Z0-9.]+:-?\d+)\]',x['材质'])
        for key in ids:
            if key not in mats:mats[key]=mat(key)
        tri=[dict(t=np.array(t,dtype=int).reshape(-1).tolist()) for t in h.get_triangles()]
        if not ids or not tri or not len(p):raise ValueError(x)
        uv=np.array(h.m_UV0)[:,:2] if h.m_UV0 else np.zeros((len(p),2))
        if kind=='wear':
            assert np.isfinite(p).all() and np.max(np.abs(p))<1.65,(label,p.min(0),p.max(0))
        if kind!='wear' and np.max(np.ptp(p,axis=0))>1.6:print('large',k,label,np.ptp(p,axis=0))
        geom=dict(p=p.reshape(-1).tolist(),uv=uv.reshape(-1).tolist(),sub=tri)
        (geo/(name+'.json')).write_text(json.dumps(geom,allow_nan=False))
        records.append(dict(name=name,group=section,kind=kind,code=code,label=label,source=k,mesh=x['网格'],joint=joint,mats=ids,slots=[int(t) for t in re.findall(r'\d+',info.get('槽位编号',''))]))
    for key,name in existing.items():
        info=catalog[key]
        records.append(dict(name=name,group=category(info['分类']),kind='base',code=key,label=info['中文名'],slots=[int(t) for t in re.findall(r'\d+',info['槽位编号'])]))
    variants=[dict(code=x['内部ID'],name=x['变体名'],tex=texture(x['贴图文件']),source=x['选择器']) for x in load('配色变体')]
    (src/'Wardrobe.json').write_text(json.dumps(dict(parts=records,materials=list(mats.values()),variants=variants),ensure_ascii=False,indent=1),encoding='utf8')
    print(Counter(x['kind'] for x in records),len(mats),len(variants),[x['label'] for x in mats.values() if not x['tex']])
if __name__=='__main__':main()

