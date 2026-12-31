from edit import *
import io
report={}
def sync(p,data):
 k=p.relative_to(M.parent).as_posix()
 path=work/'indexes'/k;path.parent.mkdir(exist_ok=True,parents=True)
 if not path.exists():path.write_bytes(p.read_bytes())
 report[k]=[hashfile(path),hashlib.sha256(data).hexdigest()]
 if p.read_bytes()!=data:p.write_bytes(data)
for n in ['HypnoWorker','Roxanne','LoveHotel']:
 p=M.parent/n.lower()/'evidence/manifest.csv'
 rows=list(csv.reader(open(p,encoding='utf-8-sig')))
 sep='/' if n=='LoveHotel' else '\\'
 index={str(Path(r[0])).lower():r for r in rows[1:]}
 for f in [*(A/'StreamingAssets'/n/'Urp').glob('*.json'),*(A/'StreamingAssets'/n/'Urp').glob('*.rxb'),*(A/'Restored'/k for k in ['SourceWardrobe.cs','SourceWardrobeAppearance.cs','SourceWardrobeUrp.cs'])]:
  k=f.relative_to(A);digest=hashfile(f)
  if str(k).lower() in index:
   row=index[str(k).lower()]
   assert row[1] in [digest,hashfile(work/'before/Assets'/k)]
   row[1]=digest
  else:rows.append([k.as_posix().replace('/',sep),digest])
 out=io.StringIO(newline='');csv.writer(out).writerows(rows)
 sync(p,out.getvalue().encode('utf-8-sig'))
for k in ['SourceWardrobe.cs','SourceWardrobeAppearance.cs']:
 f=M/'validation/wardrobe-fit/review'/k;fp=A/'Restored'/k
 assert hashfile(f) in [hashfile(fp),hashfile(work/'before/Assets/Restored'/k)]
 sync(f,fp.read_bytes())
(work/'index-changes.json').write_text(json.dumps(report,indent=1),'utf8')

