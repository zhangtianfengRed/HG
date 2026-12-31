import re,collections,json
from pathlib import Path
root=Path('recreation/Recovered/Assets')
dlls={}
for f in Path('extracted/Static/ExportedProject/Assets/Plugins').glob('*.dll.meta'):
    dlls[re.search(rb'guid: (\w+)',f.read_bytes())[1]]=f.name[:-5]
out={}
for f in root.rglob('*.unity'):
    b=f.read_bytes()
    kinds=collections.Counter(re.findall(rb'^--- !u!(\d+) ',b,re.M))
    scripts=collections.Counter(dlls.get(g,'package or other') for g in re.findall(rb'm_Script: \{fileID: -?\d+, guid: (\w+)',b))
    out[f.name]=dict(objects=kinds[b'1'],meshFilters=kinds[b'33'],scripts=scripts)
out['assets']=collections.Counter(f.suffix for f in root.rglob('*') if f.is_file() and f.suffix!='.meta')
Path('evidence/recovered.json').write_text(json.dumps(out,indent=2))
print(out)
import csv,subprocess
types=json.loads(Path('evidence/types.json').read_text(encoding='utf8'))
ids=json.loads(subprocess.check_output(['node','--openssl-legacy-provider','-e',r"""let c=require('crypto'); console.log(JSON.stringify(JSON.parse(require('fs').readFileSync(0,'utf8')).map(n=>c.createHash('md4').update('s\0\0\0'+n).digest().readInt32LE())))"""],input=json.dumps([ns+n for a,ns,n in types]).encode()))
lookup={(a.removesuffix('.dll')+'.dll',i):(ns+'.'+n).strip('.') for i,(a,ns,n) in zip(ids,types)}
with open('evidence/unlinked-scenes.csv','w',newline='',encoding='utf-8-sig') as file:
    w=csv.writer(file)
    w.writerow(['scene','objectID','object','componentID','assembly','class','scriptID'])
    for f in root.rglob('*.unity'):
        blocks=re.split(rb'^--- !u!',f.read_bytes(),flags=re.M)
        names={b.splitlines()[0].split(b'&')[1]:re.search(rb'^  m_Name: ?(.*)',b,re.M)[1].decode('utf8') for b in blocks if b.startswith(b'1 &')}
        for b in blocks:
            m=re.search(rb'm_Script: \{fileID: (-?\d+), guid: (\w+)',b)
            if not m or m[2] not in dlls:continue
            a=dlls[m[2]]
            oid=re.search(rb'm_GameObject: \{fileID: (-?\d+)',b)[1]
            w.writerow([f.name,oid.decode(),names.get(oid,''),b.splitlines()[0].split(b'&')[1].decode(),a,lookup.get((a,int(m[1])),'unknown'),int(m[1])])

