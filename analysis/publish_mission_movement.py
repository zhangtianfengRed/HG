"""Publish the four reviewed runtime edits. Keep unmodified source files outside Assets."""
from pathlib import Path
import hashlib,csv,shutil
base=Path(__file__).resolve().parents[1]
assets=base/'recreation/Recovered/Assets'
v=base/'validation'
stage=v/'mission-probe/movement'
backup=stage/'before'
def read(f):
    with f.open(encoding='utf-8-sig') as src:return list(csv.DictReader(src))
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def verify():
    for r in read(v/'mission-probe/protected-before.csv'):
        assert sha(Path(r['Path'])).upper()==r['Hash'],r['Path']
def record(file,rows):
    with file.open('w',encoding='utf-8-sig',newline='') as out:
        writer=csv.DictWriter(out,fieldnames=['path','sha256']);writer.writeheader();writer.writerows(rows)
expected={'GearLab.cs':'29f2dcf3754c4a1f3edac8fb18f5af2b10c9d31bd1f504cba6fb44774d0f3b1f',
'MissionsPreview.cs':'70807c23e664e6bc52c1947535b787d0ea550192d8db7b80b03ff379fd97bc91',
'MissionsWardrobe.cs':'852f7168551c04ef87d79f67be06fa6f2925bf123043e7d369e910f0891bede5',
'PlayerLocomotion.cs':'42da6814a7e33175d772edd8e39389aa02261d2672078cee96c24ac4de36fc23'}
verify()
for name,old in expected.items():
    path=assets/'Restored'/name
    assert path.exists() and sha(path) in (old,sha(stage/name)),name
    if (backup/name).exists():assert sha(backup/name)==old,name
assert 'error CS' not in (v/'missions-move-compile.log').read_text(encoding='utf-8-sig',errors='replace')
assert (v/'missions-move-compile.dll').stat().st_mtime>=max((stage/n).stat().st_mtime for n in expected)
backup.mkdir(exist_ok=True)
manifests=[v/'mission-probe/plus-assets.csv',v/'player/Seleka接入文件.csv']
for m in manifests:
    if not (backup/m.name).exists():shutil.copyfile(m,backup/m.name)
for name,old in expected.items():
    path=assets/'Restored'/name
    if sha(path)==old:shutil.copyfile(path,backup/name)
    assert sha(backup/name)==old
for name in expected:
    path=assets/'Restored'/name
    if sha(path)!=sha(stage/name):shutil.copyfile(stage/name,path)
for m in manifests:
    rows=read(m)
    for row in rows:
        path=Path(row['path'])
        if path.parent==Path('Restored') and path.name in expected:
            row['sha256']=sha(assets/path)
    record(m,rows)
record(stage/'applied.csv',[{'path':'Restored/'+n,'sha256':sha(assets/'Restored'/n)} for n in expected])
for name in expected:assert sha(assets/'Restored'/name)==sha(stage/name)
verify()
print('Verified 4 runtime scripts, 4 protected file hashes unchanged.')
