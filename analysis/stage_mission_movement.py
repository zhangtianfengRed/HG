"""Stage GearLab, the real player controller and mission assets into a separate Unity project."""
from pathlib import Path
import re,shutil
base=Path(__file__).resolve().parents[1]
project=base/'recreation/Recovered'
assets=project/'Assets'
out=base/'validation/MoveProbe'
assert out.resolve()==base.resolve()/'validation/MoveProbe' and out.resolve()!=project.resolve()
def copy(src,dst):
    dst.parent.mkdir(exist_ok=True,parents=True)
    if not dst.exists() or src.stat().st_size!=dst.stat().st_size or src.stat().st_mtime_ns>dst.stat().st_mtime_ns:shutil.copy2(src,dst)
for d in ['Packages','ProjectSettings']:
    for p in (project/d).iterdir():
        if p.is_file():copy(p,out/d/p.name)
meta={}
for m in assets.rglob('*.meta'):
    with m.open('rb') as f:guid=re.search(rb'(?m)^guid: ([0-9a-f]{32})',f.read(320))
    if guid:meta[guid[1]]=m.with_suffix('')
files=set()
queue=[assets/name for name in ['GearLab.unity','GearLabFloor.mat','Resources/SystemManager.prefab','Resources/dictionary.txt','zzz-externalencryptasset/Player.prefab']]
for d in ['Restored','Resources/Missions','Resources/MissionsPlus']:
    queue.extend(p for p in (assets/d).rglob('*') if p.is_file() and p.suffix!='.meta')
while queue:
    x=queue.pop()
    if x in files or not x.is_file():continue
    if x.parts[-1].endswith('.unity') and x.name!='GearLab.unity':continue
    files.add(x)
    if x.suffix.lower() not in ('.unity','.prefab','.mat','.controller','.overridecontroller','.asset','.mask','.shader'):continue
    if x.stat().st_size>2000000 and x.suffix.lower()=='.asset':continue
    for guid in set(re.findall(rb'guid: ([0-9a-f]{32})',x.read_bytes())):
        if guid in meta and meta[guid] not in files:queue.append(meta[guid])
print(len(files),sum(f.stat().st_size for f in files)//1048576,'MiB',flush=True)
assert sum(f.stat().st_size for f in files)<1.55*1024**3
for f in sorted(files):
    copy(f,out/'Assets'/f.relative_to(assets))
    m=Path(str(f)+'.meta')
    if m.is_file():copy(m,out/'Assets'/m.relative_to(assets))
for cs in ['MissionMovementCheck.cs']:
    if (base/'analysis'/cs).exists():copy(base/'analysis'/cs,out/'Assets/Editor'/cs)
print('staged isolated GearLab')
