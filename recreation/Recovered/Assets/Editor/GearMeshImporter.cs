using System.IO;
using UnityEditor;
using UnityEditor.AssetImporters;
using UnityEngine;

[ScriptedImporter(4,"gearpart",10)]
public sealed class GearMeshImporter : ScriptedImporter {
    public override void OnImportAsset(AssetImportContext ctx){
        var json=File.ReadAllText(ctx.assetPath);
        var asset=SourceWardrobe.ImportMesh(ctx.assetPath,json,ctx.DependsOnSourceAsset,
            ()=>GearImport.Load<Mesh>(ctx,"Assets/Resources/HypnoPreviewBody.asset"));
        ctx.AddObjectToAsset("part",asset);
        ctx.SetMainObject(asset);
    }
}
