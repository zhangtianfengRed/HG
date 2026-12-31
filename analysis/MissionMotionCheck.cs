using System;
using UnityEngine;
using UnityEditor;
using UnityEngine.Playables;
using UnityEngine.Animations;
using System.Linq;
using System.Collections.Generic;
using System.IO;
using Object=UnityEngine.Object;
public static class MissionMotionCheck {
 public static void Run(){
    var b=AssetBundle.LoadFromMemory(Resources.Load<TextAsset>("MissionsPlus/ExtraClips").bytes);
    var lines=new List<string>{"slot,human,seconds,poseBones,animatedBones"};
    var rig=AssetDatabase.LoadAssetAtPath<GameObject>("Assets/SelekaTestRig.prefab");
    foreach(var path in b.GetAllAssetNames().OrderBy(x=>x)){
        var c=b.LoadAsset<AnimationClip>(path);
        if(!c)throw new Exception(path);
        var go=Object.Instantiate(rig);var a=go.GetComponent<Animator>();
        a.fireEvents=false;a.applyRootMotion=false;a.cullingMode=AnimatorCullingMode.AlwaysAnimate;a.Rebind();
        var t=Enumerable.Range(0,(int)HumanBodyBones.LastBone).Select(i=>a.GetBoneTransform((HumanBodyBones)i)).Where(x=>x).ToArray();
        var rest=t.Select(x=>x.localRotation).ToArray();
        var g=PlayableGraph.Create("SM check");g.SetTimeUpdateMode(DirectorUpdateMode.Manual);
        var p=AnimationClipPlayable.Create(g,c);p.SetApplyFootIK(false);
        AnimationPlayableOutput.Create(g,"pose",a).SetSourcePlayable(p);
        g.Play();g.Evaluate(0);
        var first=t.Select(x=>x.localRotation).ToArray();
        var moved=new HashSet<int>();var changed=new HashSet<int>();
        for(int j=0;j<9;j++){
            p.SetTime(c.length*j/9);g.Evaluate(0);
            for(int i=0;i<t.Length;i++){
                if(!float.IsFinite(t[i].position.sqrMagnitude))throw new Exception(path);
                if(Quaternion.Angle(first[i],t[i].localRotation)>.25f)moved.Add(i);
                if(Quaternion.Angle(rest[i],t[i].localRotation)>.25f)changed.Add(i);
            }
        }
        lines.Add(string.Join(",",Path.GetFileNameWithoutExtension(path),c.humanMotion,c.length,changed.Count,moved.Count));
        g.Destroy();Object.DestroyImmediate(go);
    }
    b.Unload(true);File.WriteAllLines("../mission-probe/more-samples.csv",lines);
    Debug.Log("Extra clips sampled "+(lines.Count-1));
 }
}
