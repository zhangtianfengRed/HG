import sys,json,pathlib
sys.path.insert(0,r'D:\rev\tools\python-unity')
import UnityPy
P=pathlib.Path
env=UnityPy.load(str(P(P('input/source.txt').read_text(encoding='utf-8-sig').strip())/'SecretFlasherManaka_Data/data.unity3d'))
from collections import Counter
counts=Counter()
targets=[]
bindings=[]
failures=Counter()
for o in env.objects:
    typ=o.type.name
    if typ not in ('GameObject','MonoScript','MonoBehaviour','AssetBundle','ResourceManager'):continue
    counts[typ]+=1
    try:
        data=o.read(check_read=typ!='MonoBehaviour') # Only the standard component header is needed.
        if typ=='GameObject' and data.m_Name.lower() in ('player','player(clone)','uiplayer'):
            targets.append([o.assets_file.name,o.path_id,data.m_Name])
        if typ=='MonoScript' and data.m_ClassName=='PlayerController':
            targets.append([o.assets_file.name,o.path_id,data.m_Namespace+'.'+data.m_ClassName])
        if typ=='MonoBehaviour' and data.m_Script.path_id:
            script=data.m_Script.read()
            counts['resolved_script_headers']+=1
            if script.m_ClassName=='PlayerController':
                bindings.append([o.assets_file.name,o.path_id,script.m_Namespace,data.m_GameObject.path_id])
        if typ in ('AssetBundle','ResourceManager'):
            for key,_ in data.m_Container:
                if key.lower().split('/')[-1] in ('player','player.prefab'):
                    targets.append([o.assets_file.name,o.path_id,key])
    except Exception as e:
        failures[typ+':'+type(e).__name__]+=1
        if sum(failures.values())==1: print(o.assets_file.name,repr(e),o.get_raw_data()[:32].hex(),[x.path for x in o.assets_file.externals][:6])
report=dict(checked=counts,matches=targets,controller_bindings=bindings,failed=failures)
P('evidence/player-source-check.json').write_text(json.dumps(report,indent=2),encoding='utf8')
print(report)


