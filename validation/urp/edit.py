from inventory import *
def hashfile(p):return hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else ''
journal=work/'changes.json'
changes=json.loads(text(journal)) if journal.exists() else {}
def save():
 journal.write_text(json.dumps(changes,indent=1,ensure_ascii=False),'utf8')
import atexit
atexit.register(save)
def original(p):
 ref=work/'before'/p.relative_to(P)
 return text(ref if ref.exists() else p)
def write(p,data):
 k=p.relative_to(P).as_posix()
 if isinstance(data,str):data=data.encode('utf8')
 sig=hashlib.sha256(data).hexdigest()
 old=hashfile(p)
 if old==sig:return
 if k in changes:
  assert old==changes[k][1],k
 else:
  if old:
   ref=work/'before'/k;ref.parent.mkdir(exist_ok=True,parents=True)
   if not ref.exists():ref.write_bytes(p.read_bytes())
   assert hashfile(ref)==old
  changes[k]=[old,'']
 p.parent.mkdir(exist_ok=True,parents=True);p.write_bytes(data);changes[k][1]=sig
def uid(p):return hashlib.md5(('ManakaURP/'+p.relative_to(P).as_posix()).encode()).hexdigest()
def meta(p):
 if Path(str(p)+'.meta').exists():return
 what={'.cs':'MonoImporter:\n  serializedVersion: 2\n  defaultReferences: []\n  executionOrder: 0','.shader':'ShaderImporter:\n  defaultTextures: []','.asset':'NativeFormatImporter:\n  mainObjectFileID: 11400000','.mat':'NativeFormatImporter:\n  mainObjectFileID: 2100000'}.get(p.suffix,'folderAsset: yes\nDefaultImporter:' if p.is_dir() else 'DefaultImporter:')
 write(Path(str(p)+'.meta'),f'fileFormatVersion: 2\nguid: {uid(p)}\n{what}\n  externalObjects: {{}}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n')
def asset(p,data):
 write(p,data);meta(p)
 for d in p.parents:
  if d==A:break
  meta(d)
pkg=P/'Packages';lil=pkg/'jp.lilxyzw.liltoon';render=A/'ManakaRendering'
def addfile(name,loc=render):asset(loc/name,text(work/name))

