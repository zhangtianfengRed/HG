"""Default: inspect. --apply: only restore a fully matching snapshot with Unity closed."""
from pathlib import Path
import json,hashlib,sys,shutil
work=Path(__file__).resolve().parent;M=work.parents[1];P=M/'recreation/Recovered'
def sig(p):
 if not p.is_file():return ''
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
items=[];unsafe=[]
for log,root,before in [('changes.json',P,'before'),('index-changes.json',M.parent,'indexes')]:
 for k,(old,new) in json.loads((work/log).read_text(encoding='utf8')).items():
  file=(root/k).resolve();backup=(work/before/k).resolve()
  if not file.is_relative_to(root.resolve()) or not backup.is_relative_to((work/before).resolve()):raise ValueError(k)
  if sig(file)!=new or (old and sig(backup)!=old):unsafe.append(str(file))
  items.append((file,backup,old,new))
archive=work/'after-rollback'
if unsafe:
 print('Different from snapshot. No changes permitted.',len(unsafe),*unsafe[:16],sep='\n')
 sys.exit(1)
print('Verified',len(items),'paths')
if sys.argv[1:]==['--apply']:
 if archive.exists():raise FileExistsError(archive)
 for file,_,_,new in items:
  dest=archive/file.relative_to(M.parent);dest.parent.mkdir(exist_ok=True,parents=True)
  shutil.copy2(file,dest)
  if sig(dest)!=new:raise IOError(dest)
 for file,backup,old,new in items:
  if sig(file)!=new:raise IOError(file)
  if old:shutil.copy2(backup,file)
  else:
   dest=work/'withdrawn'/file.relative_to(M.parent)
   dest.parent.mkdir(exist_ok=True,parents=True)
   if dest.exists():raise FileExistsError(dest)
   file.rename(dest)
 for folder in sorted({d for f,_,old,_ in items if not old for d in f.parents if d.is_relative_to(P) and d!=P},key=lambda d:len(d.parts),reverse=True):
  if folder.is_dir() and not any(folder.iterdir()) and (folder.is_relative_to(P/'Packages/jp.lilxyzw.liltoon') or (str(folder.relative_to(P)).replace('\\','/')+'.meta' in json.loads((work/'changes.json').read_text(encoding='utf8')))):
   folder.rmdir()
 print('Restored. Documentation is historical and retained.')
else:print('Dry run only. No files changed.')

