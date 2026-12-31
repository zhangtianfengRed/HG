using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using System.IO;
using System.Linq;
using System.Collections.Generic;

public class RecoveryCheck {
    public static void OpenTitle() {
        EditorSceneManager.OpenScene("Assets/ExposureUnnoticed2/Scenes/Title.unity");
    }
    public static void Run() {
        var paths = AssetDatabase.FindAssets("t:Scene",new[]{"Assets"}).Select(AssetDatabase.GUIDToAssetPath).ToArray();
        var order = new[]{"Title","Apartment","Night_Demo 1","SpringboardLoadEmpty"};
        var list = order.Select(name => paths.Single(p=>Path.GetFileNameWithoutExtension(p)==name)).ToArray();
        if (!EditorBuildSettings.scenes.Where(s=>s.enabled).Select(s=>s.guid.ToString()).SequenceEqual(list.Select(p=>AssetDatabase.AssetPathToGUID(p)))) throw new IOException("Build GUID mismatch");
        var report = new List<string>{"scene,objects,missingScripts,meshes,renderers,cameras,rectTransforms,missingMaterials"};
        foreach(var p in list.Reverse()){
            var scene=EditorSceneManager.OpenScene(p);
            var all=scene.GetRootGameObjects().SelectMany(g=>g.GetComponentsInChildren<Transform>(true)).ToArray();
            if(!scene.isLoaded || all.Any(t=>t.name.StartsWith("Placeholder - "))) throw new IOException(p);
            var renderers=all.Select(t=>t.GetComponent<Renderer>()).Where(r=>r).ToArray();
            var meshes=all.Count(t=>t.TryGetComponent<MeshFilter>(out var f)&&f.sharedMesh);
            if(p.Contains("Apartment") && meshes==0) throw new IOException("No apartment mesh");
            var missing=all.Sum(t=>GameObjectUtility.GetMonoBehavioursWithMissingScriptCount(t.gameObject));
            var row=string.Join(",",p,all.Length,missing,meshes,renderers.Length,all.Count(t=>t.GetComponent<Camera>()),all.Count(t=>t is RectTransform),renderers.Sum(r=>r.sharedMaterials.Count(m=>!m)));
            Debug.Log("Recovered "+row);
            report.Add(row);
        }
        EditorBuildSettings.scenes=list.Select(p=>new EditorBuildSettingsScene(p,true)).ToArray();
        File.WriteAllLines("Recovery.csv",report);
    }
}
