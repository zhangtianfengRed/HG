using System.IO;
using UnityEditor;
using UnityEditor.AssetImporters;
using UnityEngine;

[ScriptedImporter(1,"geartex",10)]
public sealed class GearTextureImporter : ScriptedImporter {
    public override void OnImportAsset(AssetImportContext ctx){
        var json=File.ReadAllText(ctx.assetPath);
        var asset=SourceWardrobe.ImportTexture(json,ctx.DependsOnSourceAsset);
        ctx.AddObjectToAsset("tex",asset);
        ctx.SetMainObject(asset);
    }
}
