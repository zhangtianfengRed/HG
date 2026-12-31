from pathlib import Path
import json, re, shutil, uuid

ROOT = Path('D:/rev/projects/secret-flasher-manaka')
PROJ = ROOT / 'recreation/Recovered'
ASSETS = PROJ / 'Assets'
BACKUP = ROOT / 'analysis/backup-stubs'
BACKUP.mkdir(parents=True, exist_ok=True)

# 1. manifest.json: add official packages via local editor tarballs (offline)
manifest_path = PROJ / 'Packages/manifest.json'
manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
tgz_dir = 'file:D:/unity/Editor/Data/Resources/PackageManager/Editor'
additions = {
    'com.unity.postprocessing': f'{tgz_dir}/com.unity.postprocessing-3.4.0.tgz',
    'com.unity.animation.rigging': f'{tgz_dir}/com.unity.animation.rigging-1.2.1.tgz',
    'com.unity.burst': f'{tgz_dir}/com.unity.burst-1.8.21.tgz',
    'com.unity.mathematics': f'{tgz_dir}/com.unity.mathematics-1.2.6.tgz',
    'com.unity.test-framework': f'{tgz_dir}/com.unity.test-framework-1.1.33.tgz',
    'com.unity.ext.nunit': f'{tgz_dir}/com.unity.ext.nunit-1.0.6.tgz',
}
manifest['dependencies'].update(additions)
manifest_path.write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
print('manifest updated with', len(additions), 'packages')

# 2. move old PostProcessing stub DLL out of Plugins (official package compiles Unity.Postprocessing.Runtime itself)
for ext in ('', '.meta'):
    src = ASSETS / 'Plugins' / ('Unity.Postprocessing.Runtime.dll' + ext)
    if src.exists():
        shutil.move(str(src), str(BACKUP / src.name))
        print('moved stub', src.name, 'to backup')

# 3. remap PostProcessing script references (fileID hashes -> official .cs guids, fileID 11500000)
pp_map = {
    '-1529857597': '948f4100a11a5c24981795d21301da5c',  # PostProcessLayer
    '708136152': '8b9a305e18de0c04dbd257a21cd47087',      # PostProcessVolume
    '-2099961501': '8e6292b2c06870d4495f009f912b9600',    # PostProcessProfile
    '-472490013': 'adb84e30e02715445aeb9959894e3b4d',     # ColorGrading
    '-1437917544': '48a79b01ea5641d4aa6daa2e23605641',    # Bloom
    '359755753': 'c1cb7e9e120078f43bce4f0b1be547a7',      # AmbientOcclusion
    '-2131055571': 'b94fcd11afffcb142908bfcb1e261fba',    # MotionBlur
    '1108052085': '7a34fa72bd4185749832024e9c8010bf',     # ScreenSpaceReflections
    '-715236736': '40b924e2dad56384a8df2a1e111bb675',     # Vignette
    '383201414': '9b77c5407dc277943b591ade9e6b18c5',      # LensDistortion
    '-695574760': '30f4b897495c7ad40b2d47143e02aaba',     # PostProcessResources
}
old_pp_guid = 'e161fae64b898bc22624d03ed611378f'
old_res_guid = '397821f0d77df1a4f8c9600b1248ef5d'
pkg_res_guid = 'd82512f9c8e5d4a4d938b575d47f88d4'

pat = re.compile(r'fileID: (-?\d+), guid: ' + old_pp_guid + r', type: \d+')
changed_files = []
remap_count = 0
for ext in ('*.unity', '*.prefab', '*.asset'):
    for p in ASSETS.rglob(ext):
        txt = p.read_text(encoding='utf-8', errors='ignore')
        if old_pp_guid not in txt and old_res_guid not in txt:
            continue
        def repl(m):
            global remap_count
            fid = m.group(1)
            if fid not in pp_map:
                raise RuntimeError(f'unmapped PP fileID {fid} in {p}')
            remap_count += 1
            return f'fileID: 11500000, guid: {pp_map[fid]}, type: 3'
        new_txt = pat.sub(repl, txt)
        new_txt = new_txt.replace(old_res_guid, pkg_res_guid)
        if new_txt != txt:
            p.write_text(new_txt, encoding='utf-8')
            changed_files.append((str(p.relative_to(ASSETS)), txt.count(old_pp_guid)))
print('PP remap count', remap_count, 'files:', changed_files)

# 4. remap Rigging component script refs to official package .cs guids, move stubs out
rig_map = {
    '6957879a97d0b49978289c96469835a6': '70b342d8ce5c2fd48b8fa3147d48d1d1',  # Rig
    '3505f617ee53c82e3a2499d2d39b71db': 'fff0960ef4ea6e04eac66b4a7fd2189d',  # RigBuilder
    'c8047ffc0374a0ecb0a4930017634acb': '796b75e345bd64d47a31edd757bd2670',  # ChainIKConstraint
}
rig_files = []
for ext in ('*.unity', '*.prefab'):
    for p in ASSETS.rglob(ext):
        txt = p.read_text(encoding='utf-8', errors='ignore')
        new_txt = txt
        for oldg, newg in rig_map.items():
            new_txt = new_txt.replace(f'guid: {oldg}', f'guid: {newg}')
        if new_txt != txt:
            p.write_text(new_txt, encoding='utf-8')
            rig_files.append(str(p.relative_to(ASSETS)))
print('Rigging prefab refs remapped in:', rig_files)

rig_backup = BACKUP / 'rigging'
rig_backup.mkdir(exist_ok=True)
for name in ('Rig.cs', 'RigBuilder.cs', 'ChainIKConstraint.cs'):
    for ext in ('', '.meta'):
        s = ASSETS / 'Restored/Decrypted' / (name + ext)
        if s.exists():
            shutil.move(str(s), str(rig_backup / s.name))

# 5. official DynamicBone source files (keep bundle meta GUIDs for MonoBehaviours)
db_src_dir = Path('D:/dushi2/unity_proj/Assets/DynamicBone/Scripts')
restored_src = ROOT / 'analysis/restored-src'
restored_src.mkdir(exist_ok=True)
shutil.copyfile(db_src_dir / 'DynamicBone.cs', restored_src / 'DynamicBone.cs')
shutil.copyfile(db_src_dir / 'DynamicBoneCollider.cs', restored_src / 'DynamicBoneCollider.cs')
shutil.copyfile(db_src_dir / 'DynamicBone.cs', ASSETS / 'Restored/Decrypted/DynamicBone.cs')
shutil.copyfile(db_src_dir / 'DynamicBoneCollider.cs', ASSETS / 'Restored/Decrypted/DynamicBoneCollider.cs')
print('DynamicBone.cs guid check:', (ASSETS / 'Restored/Decrypted/DynamicBone.cs.meta').read_text().splitlines()[1])
print('DynamicBoneCollider.cs guid check:', (ASSETS / 'Restored/Decrypted/DynamicBoneCollider.cs.meta').read_text().splitlines()[1])

META = 'fileFormatVersion: 2\nguid: {guid}\nMonoImporter:\n  externalObjects: {{}}\n  serializedVersion: 2\n  defaultReferences: []\n  executionOrder: 0\n  icon: {{instanceID: 0}}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n'
for name in ('DynamicBoneColliderBase.cs', 'DynamicBonePlaneCollider.cs'):
    dst_cs = ASSETS / 'Restored/Decrypted' / name
    shutil.copyfile(db_src_dir / name, dst_cs)
    meta = dst_cs.with_name(name + '.meta')
    if not meta.exists():
        g = uuid.uuid5(uuid.NAMESPACE_URL, 'secret-flasher-manaka/dynamicbone/' + name).hex
        meta.write_text(META.format(guid=g), encoding='utf-8')
print('DynamicBone base and plane collider copied')

# check profile asset guids referenced by PostProcessVolume blocks exist
meta_guids = set()
for m in ASSETS.rglob('*.meta'):
    mm = re.search(r'guid: ([0-9a-f]{32})', m.read_text(errors='ignore'))
    if mm:
        meta_guids.add(mm.group(1))
for g in ['ee1dc5b1b9372b84da53183ab48aebdf', '907b0ef458ecaf9499f25782d9859738', pkg_res_guid]:
    print('guid present in Assets:', g, g in meta_guids, '(pkg res asset resolved via package, not Assets)')
