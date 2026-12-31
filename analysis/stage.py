from pathlib import Path
import json,shutil,collections
src=Path('extracted/Static/ExportedProject')
dest=Path('recreation/Recovered')
import sys
allowed=set('.texture2d .unity .prefab .asset .mat .mesh .anim .controller .overridecontroller .mask .physicmaterial .physicsmaterial2d .rendertexture .cubemap .spriteatlas .png .jpg .jpeg .tga .exr .hdr .ttf .otf .fontsettings .flare .guiskin .terrainlayer .lighting .shader .shadervariants .txt .bytes .json .mixer .playable'.split())
stats=collections.Counter()
for f in ([] if '--prepare' in sys.argv else (src/'Assets').rglob('*')):
    if f.is_dir():continue
    base=f.with_suffix('') if f.suffix=='.meta' else f
    if not base.is_dir() and base.suffix.lower() not in allowed:
        stats['excluded '+base.suffix]+=1
        continue
    target=dest/f.relative_to(src)
    target.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(f,target)
    stats[f.suffix]+=1
for name in ['ProjectSettings','Packages'] if '--prepare' in sys.argv else []:
    shutil.copytree('recreation/Unity/'+name,dest/name,dirs_exist_ok=True)
for f in (src/'ProjectSettings').glob('*.asset'):
    if f.stem in ['TagManager','InputManager','TimeManager','DynamicsManager','Physics2DSettings','NavMeshAreas']:
        shutil.copyfile(f,dest/'ProjectSettings'/f.name)
mods={x.name:'1.0.0' for x in Path('D:/unity/Editor/Data/Resources/PackageManager/BuiltInPackages').glob('com.unity.modules.*') if x.is_dir()}
mods.update({'com.unity.ugui':'1.0.0','com.unity.textmeshpro':'3.0.9','com.unity.timeline':'1.7.7','com.unity.inputsystem':'1.7.0'})
(dest/'Packages/manifest.json').write_text(json.dumps(dict(dependencies=mods),indent=2))
(dest/'Assets/Editor').mkdir(parents=True,exist_ok=True)
shutil.copyfile('analysis/RecoveryCheck.cs',dest/'Assets/Editor/RecoveryCheck.cs')
Path('evidence/import.json').write_text(json.dumps(stats,indent=2))
print(stats)



