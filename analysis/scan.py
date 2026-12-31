import sys, pathlib, json, collections, struct
sys.path.insert(0,r'D:\rev\tools\python-unity')
import UnityPy
d=pathlib.Path(r'F:\SteamLibrary\steamapps\common\Secret Flasher Manaka\SecretFlasherManaka_Data')
b=(d/'il2cpp_data/Metadata/global-metadata.dat').read_bytes()
off,size=struct.unpack_from('<II',b,24)
names=b[off:off+size].decode(errors='replace').split('\0')
env=UnityPy.load(str(d/'data.unity3d'))
counts=collections.Counter()
scenes=[]
for o in env.objects:
 counts[o.type.name]+=1
 if o.type.name=='BuildSettings': scenes.extend(o.read().scenes)
report=dict(UnityPy=UnityPy.__version__,scenes=scenes,counts=counts,metadataStrings=[s for s in names if s.startswith(('PlayerLocomotion','PlayerState','StageType','NpcState','SceneTransition'))])
pathlib.Path('evidence/inventory.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print(UnityPy.__version__,scenes[:15],counts.most_common(12))
