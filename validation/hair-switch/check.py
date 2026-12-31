"""Static GearLab hair checks. No Unity import or playback."""
import json
import re
from pathlib import Path

import tree_sitter as ts
import tree_sitter_c_sharp as cs

assets = Path(__file__).resolve().parents[2] / 'recreation/Recovered/Assets'
parser = ts.Parser(ts.Language(cs.language()))


def script(name):
    path = assets / 'Restored' / (name + '.cs')
    assert not parser.parse(path.read_bytes()).root_node.has_error, name
    return path.read_text(encoding='utf-8-sig')


# Trace the real default mesh through the prefab, including the inactive styles
# and the missing-prefab placeholder with a null mesh.
prefab = (assets / 'zzz-externalencryptasset/Player.prefab').read_text(encoding='utf-8-sig')
names, parents, objects, enabled = {}, {}, {}, set()
for doc in prefab.split('--- !u!')[1:]:
    kind, uid = doc.splitlines()[0].split()[:2]
    uid = uid.removeprefix('&')
    if kind == '1':
        names[uid] = re.search(r'  m_Name: (.*)', doc)[1]
        if '  m_IsActive: 1\n' in doc:
            enabled.add(uid)
    elif kind == '4':
        objects[uid] = re.search(r'm_GameObject: \{fileID: (\d+)', doc)[1]
        parents[uid] = re.search(r'm_Father: \{fileID: (\d+)', doc)[1]

by_object = {obj: uid for uid, obj in objects.items()}
hair, = [obj for obj, name in names.items() if name == 'Hair']
assert names[objects[parents[by_object[hair]]]] == 'Head'
selected = []
for doc in prefab.split('--- !u!137 &')[1:]:
    doc = doc.split('--- !u!', 1)[0]
    if '  m_Enabled: 1\n' not in doc or 'm_Mesh: {fileID: 0}' in doc:
        continue
    obj = re.search(r'm_GameObject: \{fileID: (\d+)', doc)[1]
    t = by_object[obj]
    chain = []
    while t in objects:
        chain.append(objects[t])
        t = parents[t]
    if hair in chain and all(node in enabled for node in chain if node != hair):
        selected.append(names[obj])
assert selected == ['sakura_bob_A'], selected
print('Head/Hair default mesh, including when the live root is hidden:', selected)

gear = script('GearLab')
preview = script('MissionsPreview')
mission = script('MissionsWardrobe')
base = script('SourceWardrobe')
local = script('SourceWardrobeLocal')
assert 'hairRoot:originalHair,hairHidden:hairHidden' in gear
assert 'GearActorRig.Spawn("Manaka"' in preview and 'if(!dst.IsChildOf(rig.hairRoot))' in preview
assert preview.index('OriginalHair=rig.hair;') < preview.index('item.Bind(target)')
assert 't.IsChildOf(hairRoot.transform)' in preview and 'if(!t.gameObject.activeSelf)return false' in preview
assert 'hair=preview.OriginalHair;' in base and 'h.forceRenderingOff=hasHair' in base
assert 'r.forceRenderingOff=hair' in mission and 'x.name!="PL3414"' in mission
assert 'if(a.slot==b.slot)return a.slot!="Accessory"' in base
assert 'part?.slot=="Hair" && !node.Value.forceRenderingOff' in local
assert 'h.forceRenderingOff=hairChanged' in local and 'Overridden(owner,part,obj)' in local
actor = script('SourceWardrobeActor')
figure = script('SourceWardrobeFigure')
for name in ('GearHairMotion','GearHairBake','GearActorRig','SelestiaOutfit','SourceWardrobeBake',
             '../Editor/GearActorImporter','../Editor/GearOutfitImporter'):
    script(name)
assert 'GearActorRig.Spawn(' in actor
for code in (base,actor,figure,preview):
    assert all(term not in code for term in ('new Mesh{','AddComponent<SkinnedMeshRenderer>', 'AddComponent<Animator>', '.vertices='))
assert 'new GameObject' not in actor+figure+base
assert 'hairMotion.Bind(' in base and 'TryGetComponent<GearHairMotion>' in script('SelestiaOutfit')
print('Preview, single-source, mixed wardrobe and mission C# syntax and visibility paths OK')

styles, kits = 0, []
for source in re.findall(r'new SourceWardrobe\("(\w+)",true\)', local):
    folder = assets / 'StreamingAssets' / source
    items = json.loads((folder / 'catalog.json').read_bytes())['items']
    if source == 'HypnoWorker':
        items += json.loads((folder / 'Shop/catalog.json').read_bytes())['items']
    hair_items = [item for item in items if item['slot'] == 'Hair']
    ids = {part for item in hair_items for part in item['parts']}
    for item in items:
        shared = ids.intersection(item['parts'])
        if not shared:
            continue
        if item['slot'] != 'Hair':
            assert item['slot'] == 'Set'
            assert any(shared == set(style['parts']) for style in hair_items)
            kits.append((source, item['key']))
        wear = assets / 'Resources/GearWear' / source / 'Local' / (item['key'] + '.gearwear')
        parts = json.loads(wear.read_bytes())['parts']
        assert [part['id'] for part in parts] == item['parts']
        assert all((assets.parent / part['mesh']).is_file() for part in parts)
        for part in parts:
            recipe = json.loads((assets.parent / part['mesh']).read_bytes())
            assert bool(recipe.get('hair')) == (part['id'] in shared)
    styles += len(hair_items)
    print(source, len(hair_items), 'styles,', len(ids), 'distinct hair parts')
assert styles == 54 and sorted(kits) == [('NTRMaster', 'kit-1'), ('NTRMaster', 'kit-3')]
print('Hair set members and prefab inputs OK:', kits)

extension=script('SourceWardrobeHair')
binding=script('GearHairStyle')
importer=script('../Editor/GearStyleImporter')
assert 'if(hairFolder!=null)return BuildHair(item);' in base
assert 'if(owner.hairFolder!=null)owner.OpenHair(preview);' in local
assert 'obj.nodes.Add(item.parts[i],skin)' in extension and 'instance.Bind(' in extension
assert 'new Mesh' not in extension+binding and 'new GameObject' not in extension+binding
assert 'style.mount=GearHairStyle.Mount.Original' in importer
assert 'GearHairBake.Attach(style.gameObject,true)' in importer
assert 'GearHairBake.Attach(style.gameObject,false)' in importer
assert 'sourceIndex>=commonLabels.Length' in local and 'Array.IndexOf(clothes,"发型")' in local
groups = assets/'Resources/GearStyles'
actors = {a['id']:a for a in json.loads((assets/'StreamingAssets/HypnoCast/cast.json').read_bytes())['actors']}
extra = 0
for folder in ('Manaka','Missions','HypnoCast'):
    entries = json.loads((groups/folder/'catalog.json').read_bytes())['items']
    for item in entries:
        p=groups/folder/(item['key']+'.gearstyle')
        recipe=json.loads(p.read_bytes())
        assert item['parts']==recipe['parts'] and item['slot']=='Hair'
        assert 'Seleka' not in p.read_text(encoding='utf-8')
        if folder=='Manaka':
            assert item['key'] in ('m00','m03','m09','m12','m15')
            assert 'm_Name: '+recipe['style']+'\n' in prefab
        if folder=='Missions':
            assert 'PL3414' not in recipe['parts']
            assert len(recipe['missions'])==len(recipe['parts'])
        if folder=='HypnoCast':
            actor=actors[item['key']]
            assert set(recipe['parts']).isdisjoint([actor['skin'],actor['face']])
            assert all(.88<=v<=1.22 for v in recipe['scale'].values())
        extra+=1
    print(folder, len(entries), 'local styles')
assert styles+extra==83
print('Unified Hair slot:',styles+extra,'entries. Prefab and binding checks only.')
