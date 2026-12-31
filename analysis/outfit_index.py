"""Rebuild the local GearLab lookup table. Read Unity YAML and export metadata only."""
import csv, hashlib, json, re
from functools import lru_cache
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
A = ROOT/'recreation/Recovered/Assets'
SRC = A/'SelekaSource'
PACK = A/'Resources/SelekaPack'
BASE = A/'zzz-externalencryptasset'
AR = ROOT/'extracted/DecryptedExport/ExportedProject/Assets'
SEL = ROOT/'extracted/SelekaStatic/ExportedProject/Assets'
rows = []
paths = {}
source_paths = {}

@lru_cache(None)
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def read(path):
    return path.read_text(encoding='utf-8-sig')

def rel(path):
    return path.relative_to(ROOT).as_posix() if path else ''

def value(s, name):
    m = re.search(r'^  '+name+r': *(.*)$', s, re.M)
    return m[1].strip('"\'').replace(r'\xB7','·') if m else ''

def guid(s):
    m = re.search(r'\bguid: ([0-9a-f]{32})', s)
    return m[1] if m else ''

def index(folder, table=paths):
    for meta in sorted(folder.rglob('*.meta')):
        if meta.with_suffix('').suffix.lower() in (
                '.asset','.mat','.png','.jpg','.tga','.jpeg','.hdr','.psd','.exr','.cubemap','.dds'):
            g = guid(read(meta))
            if g:
                table[g] = meta.with_suffix('')

def resolve(ref):
    key = guid(ref)
    if not key:
        return ''
    if key in ('0000000000000000f000000000000000','0000000000000000e000000000000000'):
        return 'Unity 内置 '+ref.split(',')[0]
    p = paths.get(key)
    return rel(p) if p and p.is_file() else '未定位 '+key

def maps(path):
    if not path or not path.is_file():
        return {}
    return {k:ref for k,ref in re.findall(r'^    (?:- |  )(\S+): *\n +m_Texture: \{([^}]+)\}', read(path), re.M)
            if 'fileID: 0' not in ref}

def originals(p):
    if p and p.startswith('未定位 '):
        return source_paths.get(p.split()[-1])
    if not p or p.startswith('Unity 内置'):
        return None
    asset = ROOT/p
    for base, exp in ((BASE,AR/'zzz-externalencryptasset'),(A/'DecryptedBundle',AR),
                      (A,ROOT/'extracted/Static/ExportedProject/Assets')):
        if asset.is_relative_to(base):
            source = exp/asset.relative_to(base)
            if source.is_file():
                return source
    return None

def record(group, name, obj, prefab, mesh, slot, ref, srcmat=None, expected=None):
    mat = resolve(ref)
    tex = {k:resolve(v) for k,v in maps(ROOT/mat if mat else None).items()}
    base = next((tex[k] for k in ('_MainTex','_BaseMap','_BaseColorMap') if tex.get(k)), '')
    extra = ' | '.join(k+'='+v for k,v in tex.items() if v and v!=base)
    if group=='本体':
        srcmat = originals(mat)
        expected = originals(base)
        if srcmat:
            orig = maps(srcmat)
            source = orig.get('_MainTex') or orig.get('_BaseMap')
            if source:
                expected = source_paths.get(guid(source)) or originals(resolve(source)) or expected
    state = []
    if not mat:
        state.append('空材质槽' if not guid(ref) else '材质未定位')
    elif mat.startswith('Unity 内置'):
        state.append('Unity 内置')
    elif mat.startswith('未定位 '):
        state.append('材质未定位')
    elif not base:
        if expected:
            state.append('主贴图引用待查')
        elif group=='前作':
            state.append('来源表无主图')
        else:
            state.append('未绑定主图')
    elif base.startswith('未定位 '):
        state.append('主贴图未定位')
    elif expected and group=='前作' and (ROOT/base).name!=expected.name:
        state.append('与来源图名不同')
    if '未定位 ' in extra:
        state.append('其他贴图待查')
    if expected and not expected.is_file():
        state.append('来源图文件缺失')
    if srcmat and not srcmat.is_file():
        state.append('来源材质缺失')
    if base and expected and expected.is_file() and (ROOT/base).is_file() and digest(ROOT/base)!=digest(expected):
        state.append('与源文件内容不同')
    rows.append([group,name,obj,rel(prefab),mesh,slot,mat,base,extra,rel(srcmat),rel(expected),
                 '、'.join(state) or '主图可定位'])

def matrefs(s):
    block = re.search(r'^  m_Materials:\s*\n((?:  - \{.*\}\n)+)',s,re.M)
    return re.findall(r'\{([^}]+)\}',block[1]) if block else []

def previous():
    data = json.loads(read(SRC/'SourceIndex.json'))
    materials = {m['id']:m for m in data['materials']}
    for section,sub in [('items','Clothes'),('props','Props')]:
        for i,item in enumerate(data[section]):
            name = item['name']
            path = PACK/sub/((f'{i:02}_' if section=='items' else '')+name+'.prefab')
            s = read(path)
            mesh = resolve(value(s,'garmentMesh') or value(s,'m_Mesh'))
            refs = matrefs(s)
            if len(refs)!=len(item['materials']):
                raise ValueError(f'Material count mismatch in {path}')
            for j,ref in enumerate(refs):
                m = materials[item['materials'][j]]
                record('前作',item.get('group','道具')+' / '+name,item['source'],path,mesh,j,ref,
                       SEL/m['source'], SEL/'Texture2D'/Path(m['tex']).name if m['tex'] else None)
    for clip in sorted((PACK/'Motions').glob('*.anim')):
        source = SEL/'AnimationClip'/clip.name
        rows.append(['前作动作',clip.stem,rel(source),rel(clip)]+['']*7+
                    ['源片段可定位' if source.exists() else '源片段未定位'])

def player():
    path = BASE/'Player.prefab'
    parts = re.split(r'^--- !u!\d+ &(-?\d+)\n',read(path),flags=re.M)
    blocks = list(zip(parts[1::2],parts[2::2]))
    names = {n:value(s,'m_Name') for n,s in blocks if s.startswith('GameObject:')}
    filters = {value(s,'m_GameObject'):value(s,'m_Mesh') for _,s in blocks if s.startswith('MeshFilter:')}
    for n,s in blocks:
        if s.startswith(('MeshRenderer:','SkinnedMeshRenderer:')):
            go = value(s,'m_GameObject')
            name = names[re.search(r'fileID: (-?\d+)',go)[1]]
            mesh = resolve(value(s,'m_Mesh') or filters.get(go,''))
            for j,ref in enumerate(matrefs(s) or ['']):
                record('本体',name,'Player.prefab#'+n,path,mesh,j,ref)

def legacy():
    for path in sorted((A/'Resources/GearImports').rglob('*.prefab')):
        s = read(path)
        name = ' / '.join(value(s,k) for k in ('packName','setName','partName'))
        for j,ref in enumerate(matrefs(s)):
            record('历史导入',name,value(s,'label'),path,resolve(value(s,'garmentMesh')),j,ref)

def missions():
    root = A/'Resources/Missions'
    info = json.loads(read(ROOT/'validation/mission-probe/source.json'))
    origin = ROOT/'../secret-missions/analysis'
    for item in info['items']:
        path = root/'Clothes'/(item['name']+'.prefab')
        s = read(path)
        for j,ref in enumerate(matrefs(s)):
            record('Secret Missions',item['label']+' / '+item['name'],
                   item['renderer']+' / '+item['mesh']+' / '+item['material'],path,
                   resolve(value(s,'garmentMesh')),j,ref,origin/'材质引用.csv',origin/item['texture'])
    anim = root/'Motions.bytes'
    passed = {r['name'] for r in csv.DictReader((ROOT/'validation/mission-probe/sample.csv').open(encoding='utf-8-sig')) if r['human']=='True'}
    manifest = list(csv.DictReader((ROOT/'validation/mission-probe/assets.csv').open(encoding='utf-8-sig')))
    expected = next(r['sha256'] for r in manifest if Path(r['path']).name==anim.name)
    for clip in info['clips']:
        ok = anim.is_file() and digest(anim)==expected and clip['name'] in passed
        rows.append(['Secret Missions 动作',clip['group']+' / '+clip['name'],clip['id'],rel(anim)]+['']*7+
                    ['副本试播通过' if ok else '动作包待复查'])

def missions_plus():
    root = A/'Resources/MissionsPlus'
    origin = ROOT/'../secret-missions/analysis'
    info = json.loads(read(root/'Wardrobe.json'))
    mats = {m['id']:m for m in info['materials']}
    for item in info['parts']:
        if item['kind']=='base':
            continue
        path = root/'Items'/(item['name']+'.prefab')
        s = read(path)
        mesh = resolve(value(s,'garmentMesh') or value(s,'m_Mesh'))
        refs = matrefs(s)
        if not refs or not mesh:
            raise ValueError(path)
        for j,ref in enumerate(refs):
            key = item['mats'][min(j,len(item['mats'])-1)]
            m = mats[key]
            record('Secret Missions · '+item['group'],item['label']+' / '+item['code'],
                   item['source']+' / '+item['mesh']+' / '+key,path,mesh,j,ref,
                   origin/'材质引用.csv',origin/m['path'] if m['path'] else None)
            if not m['path'] and rows[-1][-1]=='未绑定主图':
                rows[-1][-1]='源材质无主图，使用底色'
    for v in info['variants']:
        tex = root/'Textures'/v['tex']
        source = origin/'textures'/v['tex']
        ok = tex.is_file() and source.is_file() and digest(tex)==digest(source)
        rows.append(['Secret Missions · 配色',v['code']+' / '+v['name'],v['source'],rel(root/'Wardrobe.json'),
                     '','','',rel(tex),'',rel(origin/'配色变体.csv'),rel(source),'配色贴图一致' if ok else '配色待复查'])
    manifest = {Path(r['path']).name:r['sha256'] for r in csv.DictReader(
                (ROOT/'validation/mission-probe/plus-assets.csv').open(encoding='utf-8-sig'))}
    bundle = root/'ExtraClips.bytes'
    ok = all((root/n).is_file() and digest(root/n)==manifest[n] for n in ('ExtraClips.bytes','Clips.json','Face.json'))
    faces = {x['id']:x for x in json.loads(read(root/'Face.json'))['items']}
    for clip in json.loads(read(root/'Clips.json'))['clips']:
        label = '人形动作' if 95 in clip['bindings'] else '上臂姿势'
        if clip['id'] in faces:
            label = '表情映射'
            if faces[clip['id']]['omitted']:
                label += '，部分通道缺失'
        if clip.get('handKeys'):
            label += '，手持显隐同步'
        if 'zCurve' in clip:
            label = '位移近似预览，原挂点未匹配'
        raw = origin/clip['src']
        if not ok or not raw.is_file() or digest(raw)!=clip['sha']:
            label += '，文件待复查'
        rows.append(['Secret Missions 动作',clip['category']+' / '+clip['name'],
                     clip['id']+' / '+clip['slot']+' / '+rel(raw),rel(bundle)]+['']*7+[label])

def main():
    for folder in (BASE,A/'DecryptedBundle',A/'Material',A/'Texture2D',A/'Mesh',A/'Restored',
                   SRC,PACK,A/'Resources/GearImports',A/'Resources/Missions',A/'Resources/MissionsPlus'):
        index(folder)
    for folder in (AR/'zzz-externalencryptasset', AR/'Material', AR/'Texture2D'):
        index(folder,source_paths)
    previous()
    player()
    legacy()
    missions()
    missions_plus()
    target = ROOT/'服装资源明细.csv'
    with target.with_suffix('.csv.tmp').open('w',encoding='utf-8-sig',newline='') as f:
        writer = csv.writer(f)
        writer.writerow('来源 部件或动作 来源定位 工程预制体或动作 网格 材质槽 材质 主贴图 其他贴图 原导出材质 原导出主贴图 核对结果'.split())
        for row in rows:
            writer.writerow([("'"+str(s) if str(s).startswith(('=','+','-','@')) else s) for s in row])
    target.with_suffix('.csv.tmp').replace(target)
    print(Counter((r[0],r[-1]) for r in rows))
    print('Unique missing main in source',len({r[6] for r in rows if r[-1]=='来源表无主图'}))

if __name__=='__main__':
    main()
