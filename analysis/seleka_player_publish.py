from pathlib import Path
import hashlib,csv,shutil
src=Path('validation/BindProbe/Assets')
dst=Path('recreation/Recovered/Assets')
probe=Path('validation/mission-probe')
out=Path('validation/player')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def same():
    for x in csv.DictReader((probe/'protected-before.csv').open(encoding='utf-8-sig')):
        assert sha(Path(x['Path']))==x['Hash'].lower(),x
def check(file,token):
    log=Path('validation',file+'.log').read_text(encoding='utf8',errors='replace')
    assert token in log and 'Exiting batchmode successfully' in log
same()
check('VerifySelekaPlayer','PLAYER SOURCE PASS synthetic fixture only, configs=75, props=2, wear=2, clips=1, reload=true, unchanged=83')
check('VerifyMissionsPlus','Missions PASS source unchanged')
assert 'error CS' not in Path('validation/seleka-player-compile.log').read_text(encoding='utf-8-sig',errors='replace')
manifest=probe/'plus-assets.csv'
rows=list(csv.DictReader(manifest.open(encoding='utf-8-sig')))
for row in rows:assert sha(dst/row['path'])==row['sha256'],row
paths={'Restored/SelekaPlayerSource.cs':src/'SelekaPlayerSource.cs','Resources/SelekaPlayerIndex.json':src/'Resources/SelekaPlayerIndex.json'}
for name,p in list(paths.items()):
    paths[name+'.meta']=Path(str(p)+'.meta')
for key,p in paths.items():assert not (dst/key).exists() and p.is_file(),key
assert sha(dst/'Restored/GearLab.cs')==sha(probe/'GearLab.cs')
for s in ('GearLab.cs','MissionsPreview.cs'):
    shutil.copyfile(dst/'Restored'/s,out/(s+'.before.txt'))
paths['Restored/GearLab.cs']=src.parent/'GearLab.stage.cs'
paths['Restored/MissionsPreview.cs']=src/'MissionsPreview.cs'
for key,p in paths.items():
    shutil.copyfile(p,dst/key)
    assert sha(dst/key)==sha(p)
for row in rows:
    if Path(row['path']).name=='MissionsPreview.cs':row['sha256']=sha(dst/row['path'])
with manifest.open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,['path','sha256']);w.writeheader();w.writerows(rows)
with (out/'Seleka接入文件.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['path','sha256'])
    for k in paths:w.writerow([k,sha(dst/k)])
same()
print('Player preview published',len(paths),'files including metadata. No test assets copied.')

