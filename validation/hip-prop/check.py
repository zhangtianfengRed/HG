"""Static checks for the built-in Manaka accessory. No Unity import or playback."""
from pathlib import Path
import csv,json,re
import tree_sitter as ts, tree_sitter_c_sharp as cs

project=Path(__file__).resolve().parents[2]
a=project/'recreation/Recovered/Assets'
def read(path):
    return path.read_text(encoding='utf-8-sig')

# Resolve the prefab's actual object reference, not another similarly named joint.
p=a/'zzz-externalencryptasset/Player.prefab'
ds=dict(re.findall(r'--- !u!\d+ &(\d+)\n([\s\S]*?)(?=--- !u!|\Z)',p.read_text(encoding='utf-8')))
def go(r):return re.search(r'm_GameObject: .fileID: (\d+)',r)[1]
def tr(g):return ds[re.search(r'component: .fileID: (\d+)',ds[g])[1]]
def name(g):return re.search('m_Name: (.*)',ds[g])[1]
def parent(g):
 k=re.search(r'm_Father: .fileID: (\d+)',tr(g))[1]
 if k!='0':return go(ds[k])

def path(g):
    return (path(parent(g))+'/' if parent(g) else '')+name(g)
source=read(p)
mount=re.search(r'FutanariObject: \{fileID: (\d+)',source)[1]
assert path(mount)=='Player/Manustia/Armature/Hips/Anal/RotateTarget/otinpo'
parts={}
for key,doc in ds.items():
    if not doc.startswith(('SkinnedMeshRenderer:', 'MeshRenderer:')):continue
    node=go(doc)
    if not path(node).startswith(path(mount)+'/'):continue
    if '  m_Enabled: 1' not in doc:continue
    ancestor=node
    while ancestor and '  m_IsActive: 1' in ds[ancestor]:ancestor=parent(ancestor)
    if ancestor:continue
    mesh=doc if doc.startswith('Skinned') else next(d for d in ds.values() if d.startswith('MeshFilter:') and go(d)==node)
    assert re.search(r'm_Mesh: \{fileID: [1-9]',mesh)
    parts[key]=name(node)
assert len(parts)==6
assert {k for k in parts if ds[k].startswith('Skinned')}==set(re.findall(r'FutanariMesh(?:Sao|Tama): \{fileID: (\d+)',source))
rows=list(csv.reader(read(project/'服装资源明细.csv').splitlines()))
for key,label in parts.items():
    assert any(row[:3]==['本体',label,'Player.prefab#'+key] for row in rows)
print('Manaka hip accessory:',parts)
starter=json.loads(read(a/'StreamingAssets/Roxanne/Native/rig.json'))['starter']
assert starter==['Shirt0','Skirt0']
assert 'ManakaHipProp' not in read(a/'Resources/GearStyles/Manaka/catalog.json')
print('Starter clothing only:',starter)
def code(name):
    script=a/'Restored'/(name+'.cs')
    assert not ts.Parser(ts.Language(cs.language())).parse(script.read_bytes()).root_node.has_error
    return read(script)
local,base,lab=map(code,['SourceWardrobeLocal','SourceWardrobe','GearLab'])
assert 'SelectPage(ManakaTab)' in lab.split('public void ResetLab()')[1]
assert 'preview.Model.GetBoneTransform(HumanBodyBones.Hips)' in local
assert 'hips.Find("Anal/RotateTarget/otinpo")' in local
assert 'foreach(var r in renderers)r.forceRenderingOff=true;' in local
assert local.index('RegisterHipProp(owner,preview)') < local.index('IndexCatalogs();') < local.index('.OpenActor();')
assert 'group="装备道具",slot="Accessory"' in local and 'a.slot!="Accessory"' in base
assert 'x.owner==s && x.page==Tools' in local and 'Array.IndexOf(Sources,toolSources[next-1])' in local
assert 'row.owner.worn.ContainsKey(row.item.key)' in local
build=base.split('Outfit Build(Item item){')[1].split('if(hairFolder!=null)')[0]
assert 'attached.nodes.Add(item.parts[i],item.mounted[i])' in build
assert 'if(obj.root)obj.root.SetActive(true);' in base and 'if(local!=null)local.Refresh();' in base
assert 'node.Value.forceRenderingOff=replaced || obj.omitted.Contains(node.Key)' in local
release=base.split('public void Release(){')[1].split('Dispose(root);')[0]
assert 'if(item.mounted!=null)' in release and 'r.forceRenderingOff=true;' in release and 'return;' in release
assert 'worn[key].Release();worn.Remove(key)' in base and 'foreach(var x in worn.Values)x.Release();' in base
assert 'foreach(var key in owner.worn.Keys.ToArray())owner.Remove(key)' in local
print('Static source checks OK: default off, tool filter, equip, worn list, individual/all removal, close and reset.')

