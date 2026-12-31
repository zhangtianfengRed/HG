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
for fname,markers in {
    'VerifySelekaPlayer':['SELEKA INPUT PASS shoe-sock=30 hair=8 slots=32 textures=8','PLAYER SOURCE PASS'],
    'VerifySelekaEquipment':['SELEKA ITEMS PASS','original=83'],
    'SelekaPanelTest':['SELEKA PANEL PASS slot clicks=32']
}.items():
    result=Path('validation',fname+'.log').read_text(encoding='utf-8',errors='replace')
    assert all(word in result for word in markers+['Exiting batchmode successfully']),fname
log=Path('validation/seleka-items-compile.log')
assert log.exists() and 'error CS' not in log.read_text(encoding='utf-8-sig',errors='replace')
new={'Restored/SelekaEquipment.cs':src/'SelekaEquipment.cs',
     'Restored/SelekaEquipment.cs.meta':src/'SelekaEquipment.cs.meta',
     'Restored/SelekaPlayerSource.cs':src/'SelekaPlayerSource.cs',
     'Restored/GearLab.cs':src.parent/'GearLab.stage.cs'}
assert log.with_suffix('.dll').stat().st_mtime>=max(p.stat().st_mtime for p in new.values() if p.suffix=='.cs')
changed={n:p for n,p in new.items() if n not in old or sha(p)!=old[n]}
if changed:
    for name,p in changed.items():
        if name.startswith('Restored/SelekaEquipment.'):
            assert not (dest/name).exists(),name
        else:
            assert name in old and sha(dest/name)==old[name],name
    backup=manifest.parent/'pre-items'
    backup.mkdir(exist_ok=True)
    for name,p in changed.items():
        if name in old:
            temp=backup/(p.name.replace('GearLab.stage','GearLab')+'.txt')
            if temp.exists():assert sha(temp)==old[name]
            else:shutil.copyfile(dest/name,temp)
    for name,p in changed.items():
        shutil.copyfile(p,dest/name)
        old[name]=sha(p)
    with manifest.open('w',encoding='utf-8-sig',newline='') as output:
        w=csv.writer(output);w.writerow(['path','sha256']);w.writerows(sorted(old.items()))
for name,digest in old.items():assert sha(dest/name)==digest,name
protected()
print('changed',list(changed),'manifest',len(old),'protected',4)
