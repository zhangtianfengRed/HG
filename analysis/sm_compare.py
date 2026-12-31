from pathlib import Path
import UnityPy
folder=Path('validation/mission-probe')
for name in ('slots','probe.bundle'):
    b=(folder/name).read_bytes()
    env=UnityPy.load(b)
    f=next(iter(env.file.files.values()))
    print(name,b[:68],f.header, f.unity_version, f._enable_type_tree,len(f.objects))
    print(f.reader.bytes[:96])
    print([(t.class_id,t.old_type_hash) for t in f.types])
    if name=='slots':
        a=f.reader.bytes
        c=f.save()
        print(len(a),len(c),[(i,x,y)for i,(x,y) in enumerate(zip(a,c)) if x!=y][:15])
    print([(k,type(v).__name__,len(v.objects) if hasattr(v,"objects") else 0) for k,v in env.file.files.items()])
