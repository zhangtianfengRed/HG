"""Refresh existing live wardrobe script digests. Never change source dumps or archived manifests."""
from pathlib import Path
from hashlib import sha256
import csv, sys, shutil
work=Path(__file__).resolve().parent
A=work.parents[1]/'recreation/Recovered/Assets'
projects=work.parents[2]
before=work/'before'
scripts={'GearLab.cs','SourceWardrobe.cs','SourceWardrobeLocal.cs','PlayerLocomotion.cs'}
external=[projects/p/'evidence/manifest.csv' for p in ['hypnoworker','roxanne','ntr-master','lovehotel','love-room']]
external.append(projects/'hypnoworker/evidence/cast-manifest.csv')
def digest(p):return sha256(p.read_bytes()).hexdigest()
def sync(p):
    archive=before/'manifests'/p.relative_to(projects)
    if not archive.exists():
        archive.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(p,archive)
    original=archive.read_bytes()
    new=original
    for row in csv.reader(original.decode('utf-8-sig').splitlines()):
        if len(row)!=2:continue
        k=Path(row[0])
        if k.name not in scripts or k.parent!=Path('Restored'):continue
        assert row[1]==digest(before/k.name) and original.count(row[1].encode())==1
        new=new.replace(row[1].encode(),digest(A/k).encode())
    assert p.read_bytes() in (original,new),p
    if p.read_bytes()!=new and '--write' in sys.argv:p.write_bytes(new)
    print('ready' if p.read_bytes()!=new else 'current',p)
if __name__=='__main__':
    if '--external' in sys.argv:
        for p in external:sync(p)
    else:
        sync(work.parent/'atelier/manifest.csv')
        sync(work.parent/'mission-probe/movement/applied.csv')
        for name in scripts:
            target=work.parent/'wardrobe-fit/review'/name
            if target.is_file():
                assert digest(target) in (digest(before/name),digest(A/'Restored'/name))
                if '--write' in sys.argv and digest(target)!=digest(A/'Restored'/name):
                    shutil.copyfile(A/'Restored'/name,target)
