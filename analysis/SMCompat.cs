using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using UnityEngine;
using UnityEditor;
using UnityEngine.Playables;
using UnityEngine.Animations;
using Object=UnityEngine.Object;
public static class SMCompat {
    static string folder=>Path.GetFullPath(Path.Combine(Application.dataPath,"../../mission-probe"));
    public static void Template() {
        Directory.CreateDirectory(folder);
        var list=new List<string>();
        if (!AssetDatabase.IsValidFolder("Assets/ProbeSlots"))AssetDatabase.CreateFolder("Assets","ProbeSlots");
        for(int i=0;i<30;i++){
            string name="slot"+i.ToString("D2"), path="Assets/ProbeSlots/"+name+".anim";
            if(!File.Exists(path)){
                var c=new AnimationClip{name=name};
                c.SetCurve("",typeof(Transform),"localPosition.x",AnimationCurve.Linear(0,0,1,0.1f));
                AssetDatabase.CreateAsset(c,path);
            }
            list.Add(path);
        }
        AssetDatabase.SaveAssets();
        var b=new AssetBundleBuild{assetBundleName="slots",assetNames=list.ToArray()};
        if(!BuildPipeline.BuildAssetBundles(folder,new[]{b},BuildAssetBundleOptions.UncompressedAssetBundle|BuildAssetBundleOptions.ForceRebuildAssetBundle,BuildTarget.StandaloneWindows64))throw new Exception("template");
        Debug.Log("Template PASS");
    }
    public static void Test() {
        var bundle=AssetBundle.LoadFromFile(Path.Combine(folder,"probe.bundle"));
        if(!bundle)throw new Exception("bundle");
        var results=new List<string>{"slot,name,human,length,events,changedBones,animatedBones,maxHandChangeCM"};
        foreach(string path in bundle.GetAllAssetNames().OrderBy(x=>x)){
            var c=bundle.LoadAsset<AnimationClip>(path);
            var rig=Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>("Assets/SelekaTestRig.prefab"));
            var a=rig.GetComponent<Animator>();
            a.cullingMode=AnimatorCullingMode.AlwaysAnimate;a.fireEvents=false;a.applyRootMotion=false;a.Rebind();
            if(!a.isHuman || !a.avatar.isValid)throw new Exception("rig");
            var bones=Enumerable.Range(0,(int)HumanBodyBones.LastBone).Select(i=>a.GetBoneTransform((HumanBodyBones)i)).Where(x=>x).ToArray();
            var rest=bones.Select(x=>x.localRotation).ToArray();
            var hands=new[]{a.GetBoneTransform(HumanBodyBones.LeftHand),a.GetBoneTransform(HumanBodyBones.RightHand)};
            var moved=new HashSet<int>();var change=new HashSet<int>();
            var graph=PlayableGraph.Create("compat");graph.SetTimeUpdateMode(DirectorUpdateMode.Manual);
            var clip=AnimationClipPlayable.Create(graph,c);
            AnimationPlayableOutput.Create(graph,"sample",a).SetSourcePlayable(clip);
            graph.Play();
            Quaternion[] first=null;Vector3[] start=null;float diff=0;
            for(int t=0;t<=20;t++){
                clip.SetTime(c.length*t/21.0);graph.Evaluate(0);
                if(t==0){first=bones.Select(x=>x.localRotation).ToArray();start=hands.Select(x=>x.position).ToArray();}
                for(int j=0;j<bones.Length;j++){
                    if(float.IsNaN(bones[j].position.sqrMagnitude))throw new Exception(c.name);
                    if(Quaternion.Angle(rest[j],bones[j].localRotation)>1)moved.Add(j);
                    if(Quaternion.Angle(first[j],bones[j].localRotation)>1)change.Add(j);
                }
                for(int j=0;j<2;j++)diff=Mathf.Max(diff,Vector3.Distance(start[j],hands[j].position)*100);
            }
            results.Add(string.Join(",",Path.GetFileNameWithoutExtension(path),c.name,c.humanMotion,c.length,c.events.Length,moved.Count,change.Count,diff));
            graph.Destroy();Object.DestroyImmediate(rig);
        }
        File.WriteAllLines(Path.Combine(folder,"sample.csv"),results);
        bundle.Unload(true);Debug.Log("SM sampled "+(results.Count-1));
    }
}


