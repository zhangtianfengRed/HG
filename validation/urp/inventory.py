from pathlib import Path
import os, hashlib, json, re, csv, collections, struct, tarfile
target=Path(__file__).resolve().parents[2]/'recreation/Recovered/Assets'
A=target;P=A.parent;M=A.parents[2]
U=Path('D:/unity/Editor/Data/Resources/PackageManager/BuiltInPackages');urp=U/'com.unity.render-pipelines.universal'
work=M/'validation/urp';work.mkdir(exist_ok=True)
def text(p):return p.read_text(encoding='utf-8-sig')
def guid(p):return re.search(r'^guid: (\w+)',text(Path(str(p)+'.meta')),re.M)[1]
import zipfile
zp=Path('D:/rev/downloads/lilToon-source-2.4.1.zip')
z=zipfile.ZipFile(zp);prefix='lilToon-2.4.1/Assets/lilToon/'
def zs(n):return z.read(prefix+n).decode('utf8')

def sh(s):
 m=re.search(r'^\s*Shader\s+"([^"]+)',s,re.M);return m[1] if m else '?'
vendor={sh(zs(n[len(prefix):])):re.search('guid: (\\w+)',zs(n[len(prefix):]+'.meta'))[1] for n in z.namelist() if n.startswith(prefix+'Shader/') and n.endswith('.shader')}
legacy={guid(p):p for p in A.rglob('*.shader')}
def matshader(s):
 r=re.search('m_Shader: {fileID: ([-0-9]+)(?:, guid: (\\w+))?',s)
 if not r:return '?'
 return sh(text(legacy[r[2]])) if r[2] in legacy else str(r[1])
if __name__=='__main__':
 samples={}
 count=collections.Counter()
 for p in A.rglob('*.mat'):
  s=text(p);name=matshader(s);count[name]+=1;samples[name]=p
 print(count)
 print({k:str(p.relative_to(A)) for k,p in samples.items() if k.isdigit()})
 print('dups',set(legacy)&set(vendor.values()))
 s=text(samples[count.most_common(2)[1][0]]);print(s[:720])
 d=json.loads(text(M/'渲染/HypnoWorker/materials.json'));print(str(d.get('resources.assets:216'))[:450]);print(str(d['resources.assets:216']['maps'])[:300])

