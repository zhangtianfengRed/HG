from body import *
import shutil,uuid
before=Z/'before';before.mkdir(exist_ok=True)
def backup(p):
    dst=before/p.relative_to(P.parent)
    dst.parent.mkdir(parents=True,exist_ok=True)
    if not dst.exists():shutil.copyfile(p,dst)
def install(p,q):
    if q.exists() and digest(p)==digest(q):return
    if q.exists():backup(q)
    q.parent.mkdir(exist_ok=True,parents=True)
    shutil.copyfile(p,q)
def meta(p):
    q=p.with_name(p.name+'.meta')
    if q.exists():return
    guid=uuid.uuid5(uuid.NAMESPACE_URL,'wardrobe-fit/'+p.relative_to(A).as_posix()).hex
    if p.suffix=='.cs':
        t=text(A/'Restored/SourceWardrobe.cs.meta')
        t=re.sub(r'guid: [0-9a-f]+','guid: '+guid,t)
    else:
        # Keep the import description consistent with the other data in StreamingAssets.
        src=A/'StreamingAssets'/('Roxanne' if p.is_dir() else 'Roxanne/'+('catalog.json' if p.suffix=='.json' else 'meshes.rxb'))
        t=text(src.with_name(src.name+'.meta'))
        t=re.sub(r'guid: [0-9a-f]+','guid: '+guid,t)
    q.write_text(t,encoding='utf-8')
report=json.loads(text(Z/'staged-check.json'))
assert not report['live']
for s in srcs:
    root=P.parent/s.lower()
    for row in csv.DictReader(open(root/'evidence/manifest.csv',encoding='utf-8-sig')):
        if row['path'].startswith('Restored'):assert digest(A/row['path'])==row['sha256'].lower(),row
    for name,sha in report['sources'][s]['hashes'].items():assert digest(Z/'final'/s/'Native'/name)==sha
    assert not (A/'StreamingAssets'/s/'Native').exists()
assert not (A/'Restored/SourceWardrobeActor.cs').exists()
for s in srcs:
    root=P.parent/s.lower()
    backup(root/'evidence/manifest.csv')
    backup(root/'analysis/validate.py')
    pack=A/'StreamingAssets'/s/'Native'
    for name in ['meshes.rxb','textures.rxb','look.json','shapes.rxb','rig.json']:
        install(Z/'final'/s/'Native'/name,pack/name)
        meta(pack/name)
    meta(pack)
    print(s,'copied')
    p=root/'analysis/validate.py';st=text(p)
    st=st.replace("list(root.glob('*'))","sorted(f for f in root.rglob('*') if f.is_file() and f.suffix!='.meta')")
    st=st.replace("'MissionsPreview.cs','SourceWardrobe.cs']","'MissionsPreview.cs','SourceWardrobe.cs','SourceWardrobeActor.cs']")
    st=st.replace("[target/'Resources/RoxanneWear.shader']","[target/'Resources/RoxanneWear.shader',target/'Resources/SourceWearBlend.shader']")
    st=st.replace("if '--index' in sys.argv:", """# Include base skin and face rows and the dedicated mesh path on index rebuilds.
extra=project/'validation/wardrobe-fit'/(source+'-base-rows.csv')
if extra.exists() and (root/'Native/rig.json').is_file():
    for r in rows:
        if '/meshes.rxb#' not in r[4]:continue
        pid=r[4].split('#')[-1]
        if owner[pid]['floor']:continue
        r[4]=r[4].replace('/meshes.rxb#','/Native/meshes.rxb#')
        r[-1]+=' · 原配角色'
    with extra.open(encoding='utf-8-sig',newline='') as f:rows.extend(list(csv.reader(f))[1:])
if '--index' in sys.argv:""")
    assert 'rglob' in st and 'SourceWardrobeActor.cs' in st
    p.write_text(st,encoding='utf-8')
    p=root/'analysis/syntax.py'
    if p.exists():
        backup(p)
        p.write_text(text(p).replace("'MissionsPreview.cs','SourceWardrobe.cs']","'MissionsPreview.cs','SourceWardrobe.cs','SourceWardrobeActor.cs']"),encoding='utf-8')
for name in ['SourceWardrobeActor.cs','SourceWardrobe.cs','GearLab.cs']:
    install(Z/name,A/'Restored'/name);meta(A/'Restored'/name)
for name in ['validation/mission-probe/movement/applied.csv','validation/mission-probe/plus-assets.csv','validation/player/Seleka接入文件.csv']:
    p=P/name;old=text(p);new=re.sub(r'(?im)^(Restored[\\/]+GearLab\.cs,)[a-f0-9]{64}',lambda m:m[1]+digest(A/'Restored/GearLab.cs'),old)
    if new!=old:backup(p);p.write_text(new,encoding='utf-8-sig')
print('scripts installed')

