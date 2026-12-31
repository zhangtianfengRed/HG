"""Inspect current GearLab import inputs without compiling or running Unity."""
from wardrobe import *
import hashlib, zlib, tree_sitter as ts, tree_sitter_c_sharp as cs
from collections import Counter
counts=Counter()
parser=ts.Parser(ts.Language(cs.language()))
def text(p):return p.read_text(encoding='utf-8-sig')
def check_code():
    code=A/'Restored'
    files=list(code.glob('SourceWardrobe*.cs'))+[A/'Editor'/(n+'.cs') for n in [*types.values(),'GearImport']]
    for f in files:
        assert not parser.parse(f.read_bytes()).root_node.has_error,f
        assert len(guid(f))==32
    runtime=text(code/'SourceWardrobe.cs')
    bake=text(code/'SourceWardrobeBake.cs')
    assert bake.startswith('#if UNITY_EDITOR\n') and bake.strip().endswith('#endif')
    for marker in ('AddBlendShapeFrame','new Mesh','ReadMesh(','ReadSurface(','DeflateStream','RecalculateTangents','RecalculateNormals','LoadRawTextureData'):
        assert marker not in runtime and marker in bake,marker
    for marker in ('AddComponent<','new GameObject','Dispose(m);','Dispose(mesh)','File.OpenRead('):
        assert marker not in runtime,marker
    for marker in ('Resources.Load<GameObject>(path)','Object.Instantiate(prefab,parent,false)','skin.bones=','skin.rootBone=','GearLabLook.SetSurface','Resources.Load<Material>("GearLooks/'):
        assert marker in runtime,marker
    figure=text(code/'SourceWardrobeFigure.cs').split('void FitFigure(')[1].split('void SyncFigure')[0]
    assert 'SetBlendShapeWeight' in figure and 'vertices' not in figure
    assert len(re.findall(r'^\s*- e00:',text(R/'HypnoPreviewBody.asset'),re.M))==78
    print('Static C# syntax, prefab load path, editor boundary and bind template OK',flush=True)
@lru_cache(None)
def rig(p):
    r=read(A.parent/p)
    assert all(-1<=b['parent']<i and all(b['scale']) for i,b in enumerate(r['joints']))
    for part in r['parts']:
        assert all(0<=i<len(r['joints']) for i in part['palette']),part['id']
    return index(r['parts'])
@lru_cache(None)
def stream(p):return p.open('rb')
def check_mesh(name,r):
    s=r['source'];p=r['part'];k=p['id']
    native=r.get('rigFile')
    spec=rig(native)[k] if native else p
    src=next(f for f in r['files'] if f.endswith('meshes.rxb'))
    f=stream(A.parent/src)
    f.seek(spec['offset'])
    def u():return int.from_bytes(f.read(4),'little')
    n=u();assert 0<n<=2000000
    counts['vertices']+=n
    f.seek(20*n,1)
    if p.get('extraUV'):assert (S/s/(k+'.uv.bytes')).stat().st_size==16*n
    if not r['floor']:
        bones=len(spec['palette']) if native else 78
        ix=f.read(4*n);assert max(ix)<bones,(name,bones,max(ix))
        f.seek(n*16,1)
    sub=u()
    assert 0<sub<4096,(name,sub)
    for _ in range(sub):
        size=u();assert size%3==0
        f.seek(size*4,1)
    assert f.tell()==spec['offset']+spec['length'],name
    if r['floor']:return
    if not k.startswith('hw:'):
        b=r['basis']
        assert n==b['n']
        if r.get('follow'):
            panel=r['panel']
            assert n==panel['n'] and not native
            f=stream(S/s/'Appearance/follow.rxb')
            f.seek(panel['offset']+n*38)
            for _ in range(3):
                if f.tell()>=panel['end']:break
                count=u()
                assert 0<=count<=n
                f.seek(count*16,1)
                counts['follow pairs']+=count>0
            assert f.tell()==panel['end']
        else:
            start=b['native' if native else 'player']
            assert 0<=start<= (S/s/'Appearance/surface.rxb').stat().st_size-6*n
    for a in spec.get('shapes',[]):
        assert a['offset']+n*12<=(S/s/'Native/shapes.rxb').stat().st_size
        counts['native morphs']+=1
    for a in r.get('controls',[]):
        assert a['n']==n and a['offset']+len(a['weights'])*n*12<=(S/s/'Appearance/states.rxb').stat().st_size
        counts['state shapes']+=1
    axis=0
    for a in r.get('tracks',[]):
        if a.get('part')==k:
            assert a['length']==n*12*a['frames'] and a['offset']+a['length']<=(S/s/'local.rxb').stat().st_size
            counts['motion frames']+=a['frames']
            axis+=1
    for t in sorted([t for a in r.get('tracks',[]) for t in a['tracks']],key=lambda x:x['axis']):
        assert t['axis']==axis and len(t['weights'])==n
        axis+=3
        counts['prop tracks']+=1
def check_tex(r):
    for key,file in [('info','file'),('tail','mipFile')]:
        if key not in r:continue
        i=r[key]
        counts['raw bytes']+=i['size']
        if '--inflate' in sys.argv:
            f=stream(A.parent/r[file]);f.seek(i['offset'])
            assert len(zlib.decompress(f.read(i['length']),-15))==i['size'],(file,i)
    counts['mip tails']+='tail' in r
    counts['cubemaps']+=bool(r['info'].get('cube'))
def validate():
    check_code()
    collect()
    seen=set()
    for name,r in recipes.items():
        p=A.parent/name
        assert p.read_bytes()==dump(r).encode(),name
        assert guid(p)==uid(p) and uid(p) not in seen
        seen.add(uid(p))
        script=A/'Editor'/(types[p.suffix[1:]]+'.cs')
        assert guid(script) in text(Path(str(p)+'.meta'))
        if name.endswith('.gearwear'):
            assert r['parts'] and len({a['id'] for a in r['parts']})==len(r['parts'])
            for x in r['parts']:
                assert x['mesh'] in recipes and all(m in recipes for m in x['mats'])
                assert r['floor']==recipes[x['mesh']]['floor']
            counts[name.split('/')[-2]]+=1
        elif name.endswith('.gearpart'):check_mesh(name,r)
        elif name.endswith('.gearlook'):
            assert all(t['file'] in recipes for t in r['bindings'])
        else:check_tex(r)
    existing={path(p) for root in [R/'GearWear',R/'GearLooks',B] for p in root.rglob('*.gear*') if p.suffix[1:] in types}
    assert existing==recipes.keys(),existing^recipes.keys()
    print(dict(counts))
    print('Current sources, importer references and all recipe links OK. Texture inflation:', '--inflate' in sys.argv)
if __name__=='__main__':validate()
