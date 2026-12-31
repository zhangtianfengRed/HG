using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using UnityEngine;
using UnityEditor;
using UnityEngine.Playables;
using UnityEngine.Animations;
using Object=UnityEngine.Object;
public static class MissionsExtra {
    static string folder=>Path.GetFullPath(Path.Combine(Application.dataPath,"../../mission-probe"));
    public static void Run() {
        Directory.CreateDirectory(folder);
        var list=new List<string>();
        if (!AssetDatabase.IsValidFolder("Assets/ProbeSlots"))AssetDatabase.CreateFolder("Assets","ProbeSlots");
        for(int i=0;i<229;i++){
            string name="smextra"+i.ToString("D3"), path="Assets/ProbeSlots/"+name+".anim";
            if(!File.Exists(path)){
                var c=new AnimationClip{name=name};
                c.SetCurve("",typeof(Transform),"localPosition.x",AnimationCurve.Linear(0,0,1,0.1f));
                AssetDatabase.CreateAsset(c,path);
            }
            list.Add(path);
        }
        AssetDatabase.SaveAssets();
        var b=new AssetBundleBuild{assetBundleName="smextras",assetNames=list.ToArray()};
        if(!BuildPipeline.BuildAssetBundles(folder,new[]{b},BuildAssetBundleOptions.UncompressedAssetBundle|BuildAssetBundleOptions.ForceRebuildAssetBundle,BuildTarget.StandaloneWindows64))throw new Exception("template");
        Debug.Log("Template PASS");
    }
}
