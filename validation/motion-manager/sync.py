"""Record the pre-edit files once. Only update existing manifest rows whose old digest still matches."""
from pathlib import Path
import hashlib,sys,shutil,csv
here=Path(__file__).resolve().parent
root=here.parents[1]
assets=root/'recreation/Recovered/Assets'
before=here/'before'
names=['MissionsPreview.cs','MissionsWardrobe.cs','SourceWardrobe.cs','SourceWardrobeLocal.cs']
docs=['STATUS.md','服装来源索引.md','玩家装备与动作解锁.md','渲染/美术基准与后续接入.md']
review=root/'validation/wardrobe-fit/review'
manifests=[root.parent/s/'evidence/manifest.csv' for s in ('hypnoworker','roxanne','lovehotel','ntr-master','love-room')]
manifests+=[root.parent/'hypnoworker/evidence/cast-manifest.csv',root/'validation/atelier/manifest.csv',root/'validation/mission-probe/plus-assets.csv',root/'validation/mission-probe/movement/applied.csv']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def saved(p):return before/p.relative_to(root.parent)
def targets(p):
    for row in csv.reader(p.read_text(encoding='utf-8-sig').splitlines()):
        if row and row[0].replace('\\','/') in ['Restored/'+n for n in names]:
            yield assets/row[0],row[1]
if sys.argv[1]=='before':
    for p in manifests:
        for q,sig in targets(p):assert sha(q)==sig,(p,q)
    for p in manifests+[root/n for n in docs]+[assets/'Restored'/n for n in names]+[review/n for n in names if (review/n).exists()]:
        dest=saved(p)
        dest.parent.mkdir(parents=True,exist_ok=True)
        if not dest.exists():shutil.copyfile(p,dest)
        assert sha(p)==sha(dest)
elif sys.argv[1]=='sync':
    for p in manifests:
        old=saved(p).read_bytes()
        change=old
        for q,sig in targets(saved(p)):
            assert sig==sha(saved(q)) and change.count(sig.encode())==1
            change=change.replace(sig.encode(),sha(q).encode())
        assert p.read_bytes() in (old,change),p
        if change!=p.read_bytes():p.write_bytes(change)
        print('synchronized',p)
    for n in names:
        if saved(review/n).exists():
            q=assets/'Restored'/n
            assert sha(review/n) in (sha(saved(review/n)),sha(q))
            shutil.copyfile(q,review/n)

