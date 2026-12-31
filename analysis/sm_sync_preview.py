from pathlib import Path
import hashlib,csv,shutil
src=Path('validation/BindProbe/Assets')
dst=Path('recreation/Recovered/Assets')
log=Path('validation/VerifyMissionsPlus.log')
manifest=Path('validation/mission-probe/plus-assets.csv')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
rows=list(csv.DictReader(manifest.open(encoding='utf-8-sig')))
for r in rows:assert sha(dst/r['path'])==r['sha256'],r
for x in csv.DictReader(Path('validation/mission-probe/protected-before.csv').open(encoding='utf-8-sig')):
    assert sha(Path(x['Path']))==x['Hash'].lower(),x
for msg in ['SMPLUS PASS worn=93 props=75 variants=9 clips=229','Missions PASS source unchanged','Exiting batchmode successfully']:
    assert msg in log.read_text(encoding='utf8',errors='replace'),msg
for r in rows:
    p=dst/r['path']
    if p.name in ('MissionsPreview.cs','MissionsWardrobe.cs'):
        assert log.stat().st_mtime>=(src/p.name).stat().st_mtime
        shutil.copyfile(src/p.name,p)
        r['sha256']=sha(p)
    else:assert sha(src/r['path'])==r['sha256']
with manifest.open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,['path','sha256'])
    w.writeheader()
    w.writerows(rows)
print('Verified',len(rows),'entries')
