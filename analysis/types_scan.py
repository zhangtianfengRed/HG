import sys,json,pathlib
sys.path.insert(0,r'D:\rev\tools\python-unity')
import UnityPy
P=pathlib.Path
env=UnityPy.load(str(P(P('input/source.txt').read_text(encoding='utf-8-sig').strip())/'SecretFlasherManaka_Data/data.unity3d'))
types=[]
for obj in env.objects:
    if obj.type.name=='MonoScript':
        s=obj.read()
        types.append([s.m_AssemblyName,s.m_Namespace,s.m_ClassName])
P('evidence/types.json').write_text(json.dumps(types,ensure_ascii=False),encoding='utf8')
print(len(types),types[:2])
