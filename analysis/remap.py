import pathlib,re,json,subprocess,collections
P=pathlib.Path
src=P('extracted/Static/ExportedProject/Assets/Plugins')
dest=P('recreation/Recovered')
def guid(path):
    return re.search(r'^guid: (\w+)',path.read_text(encoding='utf-8-sig'),re.M)[1]
index={}
for pkg,dll in [('ugui','UnityEngine.UI'),('textmeshpro','Unity.TextMeshPro'),('timeline','Unity.Timeline'),('inputsystem','Unity.InputSystem')]:
    meta=src/(dll+'.dll.meta')
    if not meta.exists():continue
    g=guid(meta)
    for f in next((dest/'Library/PackageCache').glob('com.unity.'+pkg+'@*')).rglob('*.cs'):
        if any(x.lower() in ['editor','tests','samples~'] for x in f.parts):continue
        s=f.read_text(encoding='utf-8-sig',errors='ignore')
        ns=re.search(r'^\s*namespace\s+([\w.]+)',s,re.M)
        m=f.with_suffix('.cs.meta')
        if ns and m.exists() and re.search(r'\bclass\s+'+re.escape(f.stem)+r'\b',s):
            index[ns[1]+f.stem]=(g,guid(m))
ids=json.loads(subprocess.check_output(['node','--openssl-legacy-provider','-e',r"""let c=require('crypto'); console.log(JSON.stringify(JSON.parse(require('fs').readFileSync(0,'utf8')).map(n=>c.createHash('md4').update('s\0\0\0'+n).digest().readInt32LE())))"""],input=json.dumps(list(index)).encode()))
mapping={f'fileID: {i}, guid: {g}'.encode():(n,f'fileID: 11500000, guid: {new}'.encode()) for i,(n,(g,new)) in zip(ids,index.items())}
count=collections.Counter()
def fix(m):
    if m[0] not in mapping:return m[0]
    n,v=mapping[m[0]]
    count[n]+=1
    return v
for f in (dest/'Assets').rglob('*'):
    if f.suffix not in ['.unity','.asset','.prefab','.playable','.controller']: continue
    b=f.read_bytes()
    if b'm_Script:' not in b: continue
    out=re.sub(rb'fileID: -?\d+, guid: [a-f0-9]{32}',fix,b)
    if out!=b:f.write_bytes(out)
P('evidence/package-remap.json').write_text(json.dumps(count,indent=2))
print(sum(count.values()),count.most_common(8))
