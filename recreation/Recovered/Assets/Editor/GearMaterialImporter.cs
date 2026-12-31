using System.IO;
using UnityEditor;
using UnityEditor.AssetImporters;
using UnityEngine;

[ScriptedImporter(1,"gearlook",20)]
public sealed class GearMaterialImporter : ScriptedImporter {
    public override void OnImportAsset(AssetImportContext ctx){
        var json=File.ReadAllText(ctx.assetPath);
        var asset=SourceWardrobe.ImportMaterial(json,
            path=>GearImport.Load<Material>(ctx,path),path=>GearImport.Load<Texture>(ctx,path));
        ctx.AddObjectToAsset("look",asset);
        ctx.SetMainObject(asset);
    }
}
