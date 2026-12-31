"""Create remaining scene script classes as inert stubs and relink references.

Only classes still missing after previous relink rounds (563 references) are generated. Classes that carry restored
behaviour are left untouched. Plugin assemblies (LeTai, PostProcessing, AI.Navigation, Decal) are resolved by the stub
DLLs copied into Assets/Plugins and are skipped here.
"""
from pathlib import Path
import csv, json, re, collections, sys

ROOT = Path(__file__).resolve().parent.parent
REST = ROOT / 'recreation/Recovered/Assets/Restored'
rows = list(csv.DictReader(open(ROOT / 'evidence/unlinked-scenes.csv', encoding='utf-8-sig')))
relinked = collections.Counter()
for line in open(ROOT / 'evidence/relinked.jsonl'):
    for k, v in json.loads(line).items():
        relinked[k] += v
remaining = collections.Counter()
for r in rows:
    remaining[r['class']] += 1
for k in list(remaining):
    remaining[k] -= relinked.get(k.split('.')[-1], 0)
remaining = {k: v for k, v in remaining.items() if v > 0}

SKIP_ASSEMBLY = {'LeTai.TranslucentImage.dll', 'Unity.Postprocessing.Runtime.dll', 'Unity.AI.Navigation.dll', 'ch.sycoforge.Decal.dll'}
DONE = {'InGameManager', 'InGameReferencer', 'StageController', 'EventMethodManager', 'BaseCameraController',
        'TPCameraController', 'FaceCameraController', 'BodyCameraController', 'InventoryCameraController', 'UiPlayerController'}

bundle = {v: k for k, v in json.loads((ROOT / 'evidence/decrypted-scripts.json').read_text()).items()}
by_class = {r['class']: r for r in rows}

generated = []
for full, count in sorted(remaining.items(), key=lambda kv: -kv[1]):
    if full in by_class and by_class[full]['assembly'] in SKIP_ASSEMBLY:
        continue
    simple = full.rsplit('.', 1)[-1]
    if simple in DONE:
        continue
    if (REST / (simple + '.cs')).exists() or (REST / 'Decrypted' / (simple + '.cs')).exists():
        continue
    ns = full.rsplit('.', 1)[0] if '.' in full else ''
    body = f'public class {simple} : MonoBehaviour {{\n}}\n'
    if ns:
        body = f'namespace {ns} {{\n' + body + '}\n'
    (REST / (simple + '.cs')).write_text('using UnityEngine;\n' + body, encoding='utf8')
    generated.append((simple, count))
print('generated', len(generated), 'classes,', sum(c for _, c in generated), 'refs')

# InteractAreaController exists both in the scenes (Assembly-CSharp) and inside the models bundle prefabs.
# Keep one class using the bundle GUID and let link.py point scene references to it.
ia = REST / 'Decrypted' / 'InteractAreaController.cs'
if ia.exists():
    ia.unlink()
    (REST / 'Decrypted' / 'InteractAreaController.cs.meta').unlink()
    guid = bundle['ExposureUnnoticed2.Object3D.InteractArea.InteractAreaController']
    (REST / 'InteractAreaController.cs').write_text(
        'using UnityEngine;\nnamespace ExposureUnnoticed2.Object3D.InteractArea {\n'
        '// Shared by scene interact areas and the DildoFloor/DildoWall prefabs of the models bundle (bundle script GUID).\n'
        'public class InteractAreaController : MonoBehaviour {\n}\n}\n', encoding='utf8')
    (REST / 'InteractAreaController.cs.meta').write_text(
        f'fileFormatVersion: 2\nguid: {guid}\nMonoImporter:\n  externalObjects: {{}}\n  serializedVersion: 2\n'
        '  defaultReferences: []\n  executionOrder: 0\n  icon: {instanceID: 0}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n',
        encoding='utf8')
    print('InteractAreaController -> bundle guid', guid)
