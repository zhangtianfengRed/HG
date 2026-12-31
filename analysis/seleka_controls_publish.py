from pathlib import Path
import hashlib,csv,shutil
from sys import exit
src=Path('validation/BindProbe/Assets')
dest=Path('recreation/Recovered/Assets')
manifest=Path('validation/player/Seleka接入文件.csv')
def sha(x):return hashlib.sha256(x.read_bytes()).hexdigest()
def protected():
    for row in csv.DictReader(Path('validation/mission-probe/protected-before.csv').open(encoding='utf-8-sig')):
        assert sha(Path(row['Path'])).upper()==row['Hash']
protected()
old={r['path']:r['sha256'] for r in csv.DictReader(manifest.open(encoding='utf-8-sig'))}
for name,digest in old.items():assert sha(dest/name)==digest,name
log=Path('validation/VerifySelekaPlayer.log')
for msg in ('SELEKA INPUT PASS shoe-sock=30 hair=8 slots=32 textures=8','PLAYER SOURCE PASS','Exiting batchmode successfully'):
    assert msg in log.read_text(encoding='utf8',errors='replace')
new={'Restored/SelekaControls.cs':src/'SelekaControls.cs','Restored/SelekaControls.cs.meta':src/'SelekaControls.cs.meta',
    'Restored/SelekaPlayerSource.cs':src/'SelekaPlayerSource.cs','Resources/SelekaPlayerIndex.json':src/'Resources/SelekaPlayerIndex.json',
    'Resources/SelekaRing.meta':src/'Resources/SelekaRing.meta'}
for row in csv.DictReader(Path('validation/player/Seleka轮盘来源.csv').open(encoding='utf-8-sig')):
    key='Resources/SelekaRing/'+row['文件名']
    assert sha(src/key)==sha(Path(row['导出路径']))==row['SHA256']
    for suffix in ['','.meta']:new[key+suffix]=src/(key+suffix)
for k,p in new.items():
    assert p.is_file() and (k in old or not (dest/k).exists()),k
    assert p.stat().st_mtime<=log.stat().st_mtime,k
backup=Path('validation/player/pre-wheel')
backup.mkdir(exist_ok=True)
for k,p in new.items():
    q=dest/k
    if k in old:shutil.copyfile(q,backup/(q.name+'.txt'))
    q.parent.mkdir(exist_ok=True,parents=True)
    shutil.copyfile(p,q)
    assert sha(q)==sha(p)
    old[k]=sha(q)
with manifest.open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['path','sha256']);w.writerows(sorted(old.items()))
protected()
print('validated files',len(old))

