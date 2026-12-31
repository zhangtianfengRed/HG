using System.IO;
using UnityEditor;
using UnityEditor.AssetImporters;

// Register the imported result as a dependency, including changes to referenced raw data.
internal static class GearImport {
    internal static T Load<T>(AssetImportContext ctx,string path) where T:UnityEngine.Object {
        ctx.DependsOnArtifact(path);
        var result=AssetDatabase.LoadAssetAtPath<T>(path);
        if(!result)throw new InvalidDataException(ctx.assetPath+" 缺少导入依赖 "+path);
        return result;
    }
}
