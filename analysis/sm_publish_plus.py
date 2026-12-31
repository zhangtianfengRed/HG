"""Publish this verified trial once. Do not overwrite existing outfits or rig assets."""
from pathlib import Path
import csv, hashlib, re, shutil, json

src=Path('validation/BindProbe/Assets')
dest=Path('recreation/Recovered/Assets')
root=Path('Resources/MissionsPlus')
manifest=Path('validation/mission-probe/plus-assets.csv')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def guid(p):return re.search(r'^guid: (\w+)',p.read_text(encoding='utf-8-sig'),re.M)[1]
def unchanged():
    for x in csv.DictReader(Path('validation/mission-probe/protected-before.csv').open(encoding='utf-8-sig')):
        assert sha(Path(x['Path']))==x['Hash'].lower(),x
unchanged()
preview=dest/'Restored/MissionsPreview.cs'
wardrobe=preview.with_name('MissionsWardrobe.cs')
assert sha(preview)==sha(Path('validation/mission-probe/MissionsPreview.cs'))
assert not wardrobe.exists() and not wardrobe.with_suffix('.cs.meta').exists()
assert not (dest/root).exists()
log=Path('validation/VerifyMissionsPlus.log')
for msg in ['SMPLUS PASS worn=93 props=75 variants=9 clips=229','Missions PASS source unchanged','Exiting batchmode successfully']:
    assert msg in log.read_text(encoding='utf8',errors='replace'),msg
assert sha(src/'FaceTest.asset')==sha(dest/'zzz-externalencryptasset/trial/selestia/Body.001.asset')
assert sha(src/'Body.asset')==sha(dest/'zzz-externalencryptasset/trial/selestia/Selestia_body.asset')
assert sha(src/'ManustiaAvatar.asset')==sha(dest/'zzz-externalencryptasset/trial/selestia/ManustiaAvatar.asset')
assets=[(src/root).with_suffix('.meta')]+[p for p in sorted((src/root).rglob('*')) if p.is_file()]
guids={guid(p) for p in assets if p.suffix=='.meta'}
guids.add(guid(dest/'Restored/SelestiaOutfit.cs.meta'))
for p in assets:
    if p.suffix in ('.asset','.mat','.prefab'):
        unknown=[g for g in re.findall(r'guid: (\w+)',p.read_text()) if not g.startswith('0000000000000000') and g not in guids]
        assert not unknown,(p,unknown)
    assert not (dest/p.relative_to(src)).exists()
assert len(list((src/root).rglob('*.prefab')))==161
for p in assets+[src/'MissionsPreview.cs',src/'MissionsWardrobe.cs']:
    assert log.stat().st_mtime>=p.stat().st_mtime,p
for p in assets:
    q=dest/p.relative_to(src)
    q.parent.mkdir(exist_ok=True,parents=True)
    shutil.copyfile(p,q)
    assert sha(p)==sha(q)
for q in [wardrobe.with_suffix('.cs.meta'),wardrobe,preview]:
    shutil.copyfile(src/q.name,q)
    assert sha(q)==sha(src/q.name)
with manifest.open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f)
    w.writerow(['path','sha256'])
    for p in [preview,wardrobe]+sorted((dest/root).rglob('*')):
        if p.is_file() and p.suffix!='.meta':w.writerow([p.relative_to(dest),sha(p)])
unchanged()
print('Verified',len(assets),'files, garment references and unchanged protected assets')

