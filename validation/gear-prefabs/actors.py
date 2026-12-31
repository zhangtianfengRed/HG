"""Prefab inputs for GearLab actor rigs and existing single-mesh hairstyles."""
from assets import *
import sys

inputs={}
def recipe(name, **data):
    inputs[R/'GearActors'/(name+'.gearactor')]=data

def collect_actors():
    source=A/'StreamingAssets'
    player='Assets/zzz-externalencryptasset/Player.prefab'
    recipe('Manaka',player=player)
    recipe('Figure',player=player,figure=True)
    for i in range(9):
        recipe('Groom/'+str(i),groom='Assets/StreamingAssets/HypnoWorker/Figure/groom.rxb',style=i)
    cast=json.loads((source/'HypnoCast/cast.json').read_bytes())['actors']
    for name in ['Roxanne','HypnoWorker','HypnoCast']:
        for actor in ([x['id'] for x in cast] if name=='HypnoCast' else ['rig']):
            rig=source/name/'Native'/(actor+'.json')
            assert rig.is_file()
            recipe(name+'/'+actor,rig=rig.relative_to(A.parent).as_posix())
    def legacy(key,p,group=''):
        bones=p.read_text(encoding='utf-8-sig').split('  bones:\n')[1].split('  bodyVertexCount:')[0].splitlines()
        recipe(key,legacy=p.relative_to(A.parent).as_posix(),headIndex=bones.index('  - Head'),group=group)
    for p in (R/'SelekaPack/Clothes').glob('*.prefab'):
        if '  partType: 6\n' in p.read_text(encoding='utf-8-sig'):
            legacy('SelekaPack/Clothes/'+p.stem,p)
    for item in json.loads((R/'MissionsPlus/Wardrobe.json').read_bytes())['parts']:
        if item['group']=='发型发饰' and item['name']!='PL3414':
            legacy('Missions/'+item['name'],R/'MissionsPlus/Items'/(item['name']+'.prefab'),item['code'])

def generate_actors(generate):
    collect_actors()
    for name in ('Editor/GearActorImporter','Restored/GearActorRig','Restored/GearHairBake','Restored/GearHairMotion'):
        script=A/(name+'.cs')
        if generate and not Path(str(script)+'.meta').exists():
            write(Path(str(script)+'.meta'),f'fileFormatVersion: 2\nguid: {uid(script)}\nMonoImporter:\n  externalObjects: {{}}\n  serializedVersion: 2\n  defaultReferences: []\n  executionOrder: 0\n  icon: {{instanceID: 0}}\n')
        assert guid(script)==uid(script)
    importer=guid(A/'Editor/GearActorImporter.cs')
    for p,data in inputs.items():
        if generate:
            folder(p.parent)
            write(p,json.dumps(data,separators=(',',':'))+'\n')
            write(Path(str(p)+'.meta'),f'fileFormatVersion: 2\nguid: {uid(p)}\nScriptedImporter:\n  internalIDToNameTable: []\n  externalObjects: {{}}\n  serializedVersion: 2\n  script: {{fileID: 11500000, guid: {importer}, type: 3}}\n')
        assert guid(p)==uid(p) and json.loads(p.read_bytes())==data
        assert importer in Path(str(p)+'.meta').read_text()
    assert set(inputs)==set((R/'GearActors').rglob('*.gearactor'))
    print('GearActor inputs',len(inputs))

if __name__=='__main__':generate_actors('--write' in sys.argv)
