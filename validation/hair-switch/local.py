"""Generate or check local hair catalogues and prefab recipes without Unity."""
from pathlib import Path
import csv, io, json, re, sys
from collections import defaultdict
import numpy as np

here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'gear-prefabs'))
from assets import A,R,uid,guid,write,folder

generate='--write' in sys.argv
styles=R/'GearStyles'
inventory=[]
fits=[]
expected={}
catalogs=defaultdict(list)
def text(p):return p.read_text(encoding='utf-8-sig')
def data(p):return json.loads(p.read_bytes())
def path(p):return p.relative_to(A.parent).as_posix()
def record(p,body):
    if generate:
        folder(p.parent)
        write(p,body)
    assert p.read_bytes()==body.encode(),p
def meta(p,kind):
    record(Path(str(p)+'.meta'),f'fileFormatVersion: 2\nguid: {uid(p)}\n{kind}\n')
def output(name,columns,rows):
    buf=io.StringIO(newline='')
    w=csv.writer(buf)
    w.writerow(columns)
    w.writerows(rows)
    record(here/name,'\ufeff'+buf.getvalue())
def add(pack,key,title,parts,shop,gate,**recipe):
    assert parts and len(set(parts))==len(parts)
    p=styles/pack/(key+'.gearstyle')
    assert p not in expected
    expected[p]=dict(parts=parts,**recipe)
    catalogs[pack].append(dict(key=key,group='发型',slot='Hair',name=title,parts=parts,shop=shop,gate=gate))
    return path(p)

def player():
    root=A/'zzz-externalencryptasset'
    src=root/'Player.prefab'
    docs={n:(t,b) for t,n,b in re.findall(r'^--- !u!(\d+) &(-?\d+)\n([\s\S]*?)(?=^--- |\Z)',text(src),re.M)}
    def value(b,key):return re.search(r'^  '+re.escape(key)+r': (.*)$',b,re.M)[1]
    def ref(b,key):return re.search(r'fileID: (-?\d+)',value(b,key))[1]
    def parent(t):return ref(docs[t][1],'m_Father')
    def obj(t):return ref(docs[t][1],'m_GameObject')
    def name(g):return value(docs[g][1],'m_Name')
    tr={obj(t):t for t,(k,b) in docs.items() if k=='4'}
    by_go=defaultdict(list)
    for k,(typ,b) in docs.items():
        if typ in ('137','114'):by_go[obj(k)].append((typ,k,b))
    controller,=[b for typ,b in docs.values() if '  HairParent: ' in b and '  Hairs:\n' in b]
    hair=ref(controller,'HairParent')
    heads=re.findall(r'fileID: (\d+)',controller.split('  Hairs:\n')[1].split('  Costumes:')[0])
    assert name(hair)=='Hair' and name(obj(parent(tr[hair])))=='Head'
    records={guid(p):p for p in (root/'mhair').glob('*.asset')}
    table={}
    for k in re.findall(r'guid: (\w+)',text(root/'MHair.asset').split('  records:')[1]):
        p=records[k]
        idx=int(value(text(p),'Type'))
        assert idx not in table
        table[idx]=p
    assert set(table)==set(range(len(heads)))
    labels={x[1]:x[4] for x in csv.reader(text(R/'dictionary.txt').splitlines(),delimiter='\t') if len(x)>4}
    meshes={guid(p) for p in (root/'trial/hair').rglob('*.asset')}
    materials={guid(p) for p in (root/'trial/hair').rglob('*.mat')}
    for i,g in enumerate(heads):
        assert obj(parent(tr[g]))==hair
        live=[b for typ,k,b in by_go[g] if typ=='114' and '  HairType: ' in b]
        assert len(live)==1 and int(value(live[0],'HairType'))==i
        p=table[i]
        label=labels[value(text(p),'<NameKey>k__BackingField')]
        price=value(text(p),'<Price>k__BackingField')
        parts=[];valid=True;links=[]
        for node,entries in by_go.items():
            if node not in tr:continue
            t=tr[node]
            while t!='0' and obj(t)!=g and value(docs[obj(t)][1],'m_IsActive')=='1':t=parent(t)
            if t=='0' or obj(t)!=g:continue
            for typ,k,b in entries:
                if typ!='137' or value(b,'m_Enabled')!='1':continue
                parts.append(name(node))
                mesh=re.findall(r'guid: (\w+)',value(b,'m_Mesh'))
                mats=b.split('  m_Materials:\n')[-1].split('  m_StaticBatchInfo:')[0]
                matrefs=re.findall(r'guid: (\w+)',mats)
                if not mesh or not matrefs or '{fileID: 0}' in mats:valid=False
                if mesh:assert set(mesh)<=meshes and set(matrefs)<=materials,(name(node),mesh,matrefs)
                links.append(k+' '+','.join(mesh+matrefs))
        target=''
        if valid and parts:
            target=add('Manaka',f'm{i:02d}',label+(' · 默认' if i==0 else ''),parts,
                       f'本体 · {name(g)} · 原价 {price}','仅在预览中试穿，不读取购买状态。',
                       player=path(src),style=name(g))
        inventory.append(['Manaka',i,label,g,name(g),p.stem,price,'已接入' if target else '缺网格或材质',
                          '|'.join(parts),'|'.join(links),target])

def missions():
    groups=defaultdict(list)
    for item in data(R/'MissionsPlus/Wardrobe.json')['parts']:
        if item['group']=='发型发饰' and item['name']!='PL3414':
            assert item['kind']=='wear'
            groups[item['code']].append(item['name'])
    labels={'Apple Hair':'苹果发型','Bob Hair':'短发','level2:808':'任务默认发型'}
    assert groups.keys()==labels.keys()
    for code,parts in groups.items():
        prefabs=[]
        for key in parts:
            p=R/'GearActors/Missions'/(key+'.gearactor')
            r=data(p)
            assert r['group']==code and '  morphs: []' in text(A.parent/r['legacy'])
            prefabs.append(path(p))
        target=add('Missions',parts[0],labels[code],parts,'Secret Missions · '+code,
                   f'原主角节点，共 {len(parts)} 件。未确认独立购买条件。',missions=prefabs)
        inventory.append(['Missions',code,labels[code],'','玩家节点','MissionsPlus/Wardrobe.json','','已接入',
                          '|'.join(parts),'|'.join(prefabs),target])

def extent(points):
    v=np.percentile(points,[.1,99.9],axis=0)
    assert np.isfinite(v).all() and np.all(v[1]>v[0])
    return v
def target_face():
    face=text(A/'zzz-externalencryptasset/trial/selestia/Body.001.asset')
    n=int(re.search(r'    m_VertexCount: (\d+)',face)[1])
    raw=bytes.fromhex(re.search(r'    _typelessdata: (\w+)',face)[1])
    v=np.ndarray((n,3),'<f4',raw,strides=(40,4))
    table=face.split('  m_BindPose:\n')[1].split('  m_BoneNameHashes:')[0]
    idx=data(A/'StreamingAssets/HypnoWorker/catalog.json')['bones'].index('Head')
    bind=np.array(re.findall(r'e\d\d: (\S+)',table),dtype=float).reshape(-1,4,4)[idx]
    return extent(v@bind[:3,:3].T+bind[:3,3])
def vec(v):return dict(zip('xyz',np.round(v,7).tolist()))
def cast():
    src=A/'StreamingAssets/HypnoCast'
    selected=defaultdict(list)
    for row in csv.DictReader(text(here/'cast.csv').splitlines()):selected[row['actor']].append(row['renderer'])
    target=target_face()
    for actor in data(src/'cast.json')['actors']:
        key=actor['id']
        parts=selected[key]
        assert not {actor['skin'],actor['face']}.intersection(parts)
        wear=R/'GearWear/HypnoCast/Native'/(key+'.gearwear')
        refs={x['id']:x for x in data(wear)['parts']}
        for k in parts:
            assert data(A.parent/refs[k]['mesh'])['hair']
            assert refs[k]['mats'] and all((A.parent/m).is_file() for m in refs[k]['mats'])
        rig=data(src/'Native'/(key+'.json'))
        face=next(x for x in rig['parts'] if x['id']==actor['face'])
        with (src/'Native/meshes.rxb').open('rb') as stream:
            stream.seek(face['offset'])
            n=int.from_bytes(stream.read(4),'little')
            bounds=extent(np.fromfile(stream,'<f4',3*n).reshape(n,3))
        # Match the robust face envelope, anchoring the crown and forehead.
        scale=np.clip((target[1]-target[0])/(bounds[1]-bounds[0]),.88,1.22)
        offset=target[1]-scale*bounds[1]
        offset[0]=(target[:,0].mean()-scale[0]*bounds[:,0].mean())
        fits.append([key,*scale,*offset,*((bounds[0]*scale+offset-target[0])*1000)])
        title=actor['title']+' · '+actor['baseName']
        target_path=add('HypnoCast',key,title,parts,'HypnoCast · '+key+' · 角色原配发型',
                        '保留预制体配色。未确认独立商店或存档解锁条件。',cast=path(wear),scale=vec(scale),offset=vec(offset))
        inventory.append(['HypnoCast',key,title,'',actor['baseName'],path(wear),'','已接入','|'.join(parts),
                          '|'.join(refs[k]['mesh'] for k in parts),target_path])

def main():
    player();missions();cast()
    for file in ('Editor/GearStyleImporter','Restored/GearHairStyle','Restored/SourceWardrobeHair'):
        p=A/(file+'.cs')
        assert p.is_file()
        meta(p,'MonoImporter:\n  externalObjects: {}\n  serializedVersion: 2\n  defaultReferences: []\n  executionOrder: 0\n  icon: {instanceID: 0}')
    importer=guid(A/'Editor/GearStyleImporter.cs')
    for pack,items in catalogs.items():
        p=styles/pack/'catalog.json'
        record(p,json.dumps(dict(items=items),ensure_ascii=False,indent=2)+'\n')
        meta(p,'TextScriptImporter:\n  externalObjects: {}')
    for p,recipe in expected.items():
        record(p,json.dumps(recipe,ensure_ascii=False,separators=(',',':'))+'\n')
        meta(p,'ScriptedImporter:\n  internalIDToNameTable: []\n  externalObjects: {}\n  serializedVersion: 2\n  script: {fileID: 11500000, guid: '+importer+', type: 3}')
    assert set(expected)==set(styles.rglob('*.gearstyle'))
    output('local.csv',['来源','编号','显示名','节点ID','节点或角色','来源定位','价格','状态','部件','引用','预制体'],inventory)
    output('fit.csv',['actor','sx','sy','sz','tx','ty','tz','left_mm','chin_mm','back_mm'],fits)
    print('Local hair groups', {s:len(items) for s,items in catalogs.items()})
    print('Missing native groups:',[r[1] for r in inventory if not r[-1]])
    print('Local style prefab inputs:',len(expected),'renderer references:',sum(len(x['parts']) for x in expected.values()))

if __name__=='__main__':main()
