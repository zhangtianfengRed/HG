using System;
using System.Linq;
using System.IO;
using UnityEditor;
using UnityEngine;
using Object=UnityEngine.Object;
public class MissionFaceCheck{
 public static void Run(){
    var b=AssetBundle.LoadFromMemory(Resources.Load<TextAsset>("MissionsPlus/ExtraClips").bytes);
    var root=new GameObject("proxy");
    var parent=root.transform;
    foreach(var n in "Geometry/EyoDefault/Body".Split('/')){var t=new GameObject(n);t.transform.SetParent(parent,false);parent=t.transform;}
    var face=parent.gameObject.AddComponent<SkinnedMeshRenderer>();
    var m=face.sharedMesh=AssetDatabase.LoadAssetAtPath<Mesh>("Assets/FaceTest.asset");
    face.enabled=false;
    Debug.Log("Face shapes "+m.blendShapeCount);
    foreach(var c in b.LoadAllAssets<AnimationClip>().Where(x=>!x.humanMotion)){
        for(int i=0;i<m.blendShapeCount;i++)face.SetBlendShapeWeight(i,0);
        c.SampleAnimation(root,c.length*.5f);
        var used=Enumerable.Range(0,m.blendShapeCount).Where(i=>Mathf.Abs(face.GetBlendShapeWeight(i))>.1f).ToArray();
        Debug.Log("SMFACE "+c.name+" | "+used.Length+" "+string.Join(",",used.Take(5).Select(m.GetBlendShapeName)));
    }
    Object.DestroyImmediate(root);b.Unload(true);
 }
}
