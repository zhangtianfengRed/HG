"""Publish this verified trial once. Do not overwrite existing outfits or rig assets."""
from pathlib import Path
import csv, hashlib, re, shutil, json

src=Path('validation/BindProbe/Assets')
dest=Path('recreation/Recovered/Assets')
root=Path('Resources/Missions')
manifest=Path('validation/mission-probe/assets.csv')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def guid(p):return re.search(r'^guid: (\w+)',p.read_text(encoding='utf-8-sig'),re.M)[1]
def unchanged():
    for x in csv.DictReader(Path('validation/mission-probe/protected-before.csv').open(encoding='utf-8-sig')):
        assert sha(Path(x['Path']))==x['Hash'].lower(),x
unchanged()
old=dest/'Restored/GearLab.cs'
staged=Path('validation/mission-probe/GearLab.cs')
assert not (dest/root).exists() and not (dest/'Restored/MissionsPreview.cs').exists()
assert 'MissionsPreview' not in old.read_text(encoding='utf-8-sig')
assert sha(src/'MissionsPreview.cs')==sha(staged.with_name('MissionsPreview.cs'))
assert sha(src/'Body.asset')==sha(dest/'zzz-externalencryptasset/trial/selestia/Selestia_body.asset')
assert sha(src/'ManustiaAvatar.asset')==sha(dest/'zzz-externalencryptasset/trial/selestia/ManustiaAvatar.asset')
assert 'Missions PASS source unchanged' in Path('validation/VerifyMissions.log').read_text()
assert 'MissionsBuild PASS' in Path('validation/MissionsBuild.log').read_text()
assert Path('validation/VerifyMissions.log').stat().st_mtime>=Path('validation/MissionsBuild.log').stat().st_mtime
assets=[(src/root).with_suffix('.meta')]+[p for p in sorted((src/root).rglob('*')) if p.is_file()]
guids={guid(p) for p in assets if p.suffix=='.meta'}
guids.add(guid(dest/'Restored/SelestiaOutfit.cs.meta'))
for p in assets:
    if p.suffix in ('.asset','.mat','.prefab'):
        unknown=[g for g in re.findall(r'guid: (\w+)',p.read_text()) if not g.startswith('0000000000000000') and g not in guids]
        assert not unknown,(p,unknown)
    assert not (dest/p.relative_to(src)).exists()
for p in assets:
    q=dest/p.relative_to(src)
    q.parent.mkdir(exist_ok=True,parents=True)
    shutil.copyfile(p,q)
    assert sha(p)==sha(q)
for name in ('MissionsPreview.cs','MissionsPreview.cs.meta'):
    shutil.copyfile(src/name,dest/'Restored'/name)
shutil.copyfile(src.parent/'missions.json',Path('validation/mission-probe/source.json'))
shutil.copyfile(old,Path('validation/mission-probe/GearLab.before.txt'))
shutil.copyfile(staged,old)
with manifest.open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f)
    w.writerow(['path','sha256'])
    for p in sorted((dest/root).rglob('*')):
        if p.is_file() and p.suffix!='.meta':w.writerow([p.relative_to(dest),sha(p)])
unchanged()
print('Verified',len(assets),'files, garment references and unchanged protected assets')

