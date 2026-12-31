"""Merge AssetRipper export of the decrypted models bundle into the recovered project.

- Copies bundle assets (animations, materials, meshes, textures, shaders, prefabs, scriptable objects)
  keeping original GUIDs so internal references stay valid.
- Copies selected AR-generated plugin stub DLLs that the scenes reference (LeTai, PostProcessing, AI.Navigation, Decal).
- Generates MonoBehaviour stub scripts for the 70 bundle scripts with the bundle's GUIDs
  (hand-written implementations in analysis/restored-src/ take precedence).
"""
from pathlib import Path
import json, re, shutil, sys, uuid

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'extracted/DecryptedExport/ExportedProject/Assets'
DST = ROOT / 'recreation/Recovered/Assets'
STATIC = ROOT / 'extracted/Static/ExportedProject/Assets'

# 1. plugin stub DLLs (resolve 25 scene references without touching Assembly-CSharp)
(DST / 'Plugins').mkdir(exist_ok=True)
for name in ['LeTai.TranslucentImage.dll', 'Unity.AI.Navigation.dll', 'ch.sycoforge.Decal.dll']:
    for ext in ('', '.meta'):
        s = STATIC / 'Plugins' / (name + ext)
        if not s.exists():
            print('missing plugin', s); continue
        shutil.copyfile(s, DST / 'Plugins' / s.name)

# 2. bundle assets
dirs = ['AnimationClip', 'AnimatorController', 'AudioMixerController', 'Flare', 'Material', 'Mesh',
        'MonoBehaviour', 'Shader', 'Texture2D', 'zzz-externalencryptasset']
def guid_of(p):
    if not p.exists():
        return None
    m = re.search(r'^guid: (\w+)', p.read_text(encoding='utf8', errors='ignore'), re.M)
    return m.group(1) if m else None
copied = 0
collisions = 0
for d in dirs:
    s = SRC / d
    if not s.exists():
        continue
    for f in s.rglob('*'):
        if f.is_dir() or f.suffix.lower() in ('.cs', '.asmdef', '.dll') or f.suffix == '.meta':
            continue
        rel = f.relative_to(SRC)
        meta = f.with_name(f.name + '.meta')
        sf = STATIC / rel
        smeta = sf.with_name(sf.name + '.meta')
        gd, gs = guid_of(meta), guid_of(smeta)
        if sf.exists() and smeta.exists() and gd and gs and gd != gs:
            # Same path exists in the main-package export with a different GUID (AssetRipper assigns GUIDs per
            # export). Scene references use the main-package GUID, bundle prefabs/materials use the bundle GUID:
            # keep the main-package asset at its path and put the bundle copy under DecryptedBundle.
            for src, dst in ((sf, DST / rel), (smeta, DST / (str(rel) + '.meta'))):
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src, dst)
            t = DST / 'DecryptedBundle' / rel
            t.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(f, t)
            shutil.copyfile(meta, DST / 'DecryptedBundle' / (str(rel) + '.meta'))
            collisions += 1
        else:
            t = DST / rel
            t.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(f, t)
            if meta.exists():
                mt = DST / (str(rel) + '.meta')
                mt.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(meta, mt)
        copied += 1
print('copied asset files', copied, 'guid collisions moved to DecryptedBundle', collisions)

# 2b. audio assets excluded from the first static import: original AudioClip (.ogg) and Master mixer
for d in ['AudioClip', 'AudioMixerController']:
    sdir = STATIC / d
    if not sdir.exists():
        continue
    n = 0
    for f in sdir.rglob('*'):
        if f.is_dir():
            continue
        rel = f.relative_to(STATIC)
        t = DST / rel
        t.parent.mkdir(parents=True, exist_ok=True)
        if not t.exists():
            shutil.copyfile(f, t)
            n += 1
    print('copied static', d, n)

# 3. scripts
g2c = json.loads((ROOT / 'evidence/decrypted-scripts.json').read_text())
out = DST / 'Restored/Decrypted'
out.mkdir(parents=True, exist_ok=True)
hand = ROOT / 'analysis/restored-src'
handnames = {p.stem for p in hand.glob('*.cs')} if hand.exists() else set()
META = 'fileFormatVersion: 2\nguid: {guid}\nMonoImporter:\n  externalObjects: {{}}\n  serializedVersion: 2\n  defaultReferences: []\n  executionOrder: 0\n  icon: {{instanceID: 0}}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n'
generated = 0
for guid, full in g2c.items():
    ns, _, cls = full.rpartition('.')
    if cls in handnames:
        continue
    if cls in ('Rig', 'RigBuilder', 'ChainIKConstraint'):
        # provided by official com.unity.animation.rigging package
        continue
    if (DST / 'Restored' / (cls + '.cs')).exists():
        # class implemented directly under Restored/ (e.g. InteractAreaController shared with scene refs)
        continue
    cs = out / (cls + '.cs')
    if not cs.exists():
        body = f'public class {cls} : MonoBehaviour {{\n}}\n'
        if ns:
            body = f'namespace {ns} {{\n' + body + '}\n'
        cs.write_text('using UnityEngine;\n' + body, encoding='utf8')
        (out / (cls + '.cs.meta')).write_text(META.format(guid=guid), encoding='utf8')
        generated += 1
by_class = {f.rsplit('.', 1)[-1]: g for g, f in g2c.items()}
rest = DST / 'Restored'
for p in hand.glob('*.cs'):
    if p.stem in by_class:
        # class lives in the models bundle (Player.prefab references it by the bundle script GUID)
        shutil.copyfile(p, out / p.name)
        (out / (p.name + '.meta')).write_text(META.format(guid=by_class[p.stem]), encoding='utf8')
    else:
        shutil.copyfile(p, rest / p.name)
        meta = rest / (p.name + '.meta')
        if not meta.exists():
            g = uuid.uuid5(uuid.NAMESPACE_URL, 'secret-flasher-manaka/' + p.stem).hex
            meta.write_text(META.format(guid=g), encoding='utf8')
print('generated stubs', generated, 'hand-written', len(handnames))
