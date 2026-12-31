using System.IO;
using UnityEditor;
using UnityEditor.AssetImporters;
using UnityEngine;

[ScriptedImporter(1,"gearwear",30)]
public sealed class GearOutfitImporter : ScriptedImporter {
#pragma warning disable 0649
    [System.Serializable] class Outfit { public string name; public bool floor; public Part[] parts; }
    [System.Serializable] class Part { public string id,mesh; public string[] mats; }
#pragma warning restore 0649
    public override void OnImportAsset(AssetImportContext ctx){
        var json=File.ReadAllText(ctx.assetPath);
        var recipe=JsonUtility.FromJson<Outfit>(json);
        // Unity imports this GameObject as a prefab. Set it inactive before adding any renderers.
        var asset=new GameObject(recipe.name){layer=30};
        asset.SetActive(false);
        try{
            foreach(var part in recipe.parts){
                var node=new GameObject(part.id){layer=30};
                node.transform.SetParent(asset.transform,false);
                var mesh=GearImport.Load<Mesh>(ctx,part.mesh);
                Renderer renderer;
                if(recipe.floor){
                    node.AddComponent<MeshFilter>().sharedMesh=mesh;
                    renderer=node.AddComponent<MeshRenderer>();
                }else{
                    var skin=node.AddComponent<SkinnedMeshRenderer>();
                    skin.sharedMesh=mesh;
                    skin.updateWhenOffscreen=true;
                    renderer=skin;
                }
                renderer.sharedMaterials=System.Array.ConvertAll(part.mats,path=>GearImport.Load<Material>(ctx,path));
            }
            GearHairBake.Attach(asset,ctx.assetPath.Contains("/Native/"));
        }catch{Object.DestroyImmediate(asset);throw;}
        ctx.AddObjectToAsset("wear",asset);
        ctx.SetMainObject(asset);
    }
}
