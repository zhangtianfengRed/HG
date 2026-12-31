from edit import *
rest=A/'Restored'
for name in ['ManakaLookFeature.cs','ManakaLook.shader']:addfile(name)
addfile('SourceWardrobeUrp.cs',rest)
def patch(p,replacements):
 s=original(p)
 for old,new in replacements:
  assert old in s,old
  s=s.replace(old,new)
 write(p,s)
patch(rest/'SourceWardrobe.cs',[
('public bool linear;','public bool linear,cube;'),
('Dictionary<string,Texture2D>','Dictionary<string,Texture>'),
('Texture2D Tex(string id)','Texture Tex(string id)'),
('File.OpenRead(detailImages.Contains(id)?','File.OpenRead(id.StartsWith("extra:")?PathOf("Urp/extra.rxb"):detailImages.Contains(id)?'),
('        var t=new Texture2D(info.width','        if(info.cube){var cube=LoadCube(info,data);textures.Add(id,cube);return cube;}\n        var t=new Texture2D(info.width'),
('shader=Resources.Load<Shader>("RoxanneWear");','shader=UsesUrp?LookShader("lilToon"):Resources.Load<Shader>("RoxanneWear");'),
('blendShader=Resources.Load<Shader>("SourceWearBlend");','blendShader=UsesUrp?null:Resources.Load<Shader>("SourceWearBlend");'),
('if(styles.TryGetValue(id,out var profile))return FromStyle(s,profile);','if(UsesUrp)return FromUrp(s);\n        if(styles.TryGetValue(id,out var profile))return FromStyle(s,profile);'),
('        foreach(var id in textures.Keys.ToArray())','        foreach(var id in mats.Keys)if(urpLooks.TryGetValue(id,out var look))foreach(var map in look.maps)refs.Add(map.id);\n        foreach(var id in textures.Keys.ToArray())')])
patch(rest/'SourceWardrobeAppearance.cs',[
('toon=Resources.Load<Shader>("WardrobeToon");','if(UsesUrp)OpenUrp();\n        toon=UsesUrp?shader:Resources.Load<Shader>("WardrobeToon");'),
('panels.Clear();panelRest=null;', 'urpLooks.Clear();clothGloss.Clear();panels.Clear();panelRest=null;'),
('            foreach(var pair in mats)\n                if(styles.TryGetValue(pair.Key,out var style) && style.cloth)pair.Value.SetFloat("_Shine",shine);','''            foreach(var pair in mats){
                if(UsesUrp){
                    if(clothGloss.TryGetValue(pair.Key,out float gloss))pair.Value.SetFloat("_Smoothness",gloss*shine);
                }else if(styles.TryGetValue(pair.Key,out var style) && style.cloth)pair.Value.SetFloat("_Shine",shine);
            }''')])
for name in ['GearLabBuilder.cs','InGameTrial.cs']:patch(A/'Editor'/name,[('Shader.Find("Standard")','Shader.Find("Universal Render Pipeline/Lit")')])
lit=guid(urp/'Shaders/Lit.shader')
bank={'lilToon','Hidden/lilToonCutout','Hidden/lilToonTransparent','Universal Render Pipeline/Lit'}
for p in (A/'StreamingAssets').glob('*/Urp/materials.json'):bank.update(x['shader'] for x in json.loads(text(p))['profiles'])
for name in sorted(bank):
 g=lit if name=='Universal Render Pipeline/Lit' else vendor[name]
 stem=name.replace(' ','_').replace('/','_')
 asset(A/'Resources/ManakaToon'/(stem+'.mat'),f"""%YAML 1.1
%TAG !u! tag:unity3d.com,2011:
--- !u!21 &2100000
Material:
  serializedVersion: 8
  m_ObjectHideFlags: 0
  m_Name: {stem}
  m_Shader: {{fileID: 4800000, guid: {g}, type: 3}}
  m_Parent: {{fileID: 0}}
  m_ValidKeywords: []
  m_InvalidKeywords: []
  m_LightmapFlags: 4
  m_CustomRenderQueue: -1
  stringTagMap: {{}}
  disabledShaderPasses: []
  m_SavedProperties:
    serializedVersion: 3
    m_TexEnvs: []
    m_Ints: []
    m_Floats: []
    m_Colors: []
  m_BuildTextureStacks: []
""")
print('bank',len(bank))

