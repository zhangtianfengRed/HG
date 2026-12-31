using System;
using System.Linq;
using UnityEditor;
using UnityEngine;
using Object=UnityEngine.Object;
public static class VerifyMissionsPlus{
 public static void Run(){
    var original=Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>("Assets/SelekaTestRig.prefab"));
    var actor=original.GetComponent<Animator>();
    var camera=new GameObject("view").AddComponent<Camera>();
    var face=new GameObject("Body.001").AddComponent<SkinnedMeshRenderer>();
    face.transform.SetParent(actor.transform,false);
    face.sharedMesh=AssetDatabase.LoadAssetAtPath<Mesh>("Assets/FaceTest.asset");
    face.rootBone=actor.GetBoneTransform(HumanBodyBones.Head);
    face.bones=Enumerable.Repeat(face.rootBone,face.sharedMesh.bindposes.Length).ToArray();
    var p=new MissionsPreview();var mesh=new Mesh();
    void Check(bool b,string what){if(!b)throw new Exception("SMPLUS "+what);}
    try{
        p.Open(actor,camera,null,new GameObject[0]);
        var clone=p.Model.GetComponentsInChildren<SkinnedMeshRenderer>(true).First(x=>x.sharedMesh==face.sharedMesh);
        int worn=0,props=0,clips=0,expressions=0;
        foreach(var part in p.Parts){
            if(part.kind=="wear"||part.kind=="base"){
                p.Wear(part.code,true);
                var r=p.Fitted(part).GetComponent<SkinnedMeshRenderer>();
                Check(p.Active(part)&&r.bones.All(x=>x.IsChildOf(p.Model.transform))&&r.gameObject.layer==30,part.name);
                Check(r.sharedMaterials.All(m=>m&&m.shader.isSupported),part.name+" material");
                r.BakeMesh(mesh);
                Check(mesh.vertexCount>0&&mesh.bounds.size.sqrMagnitude<12&&mesh.bounds.center.sqrMagnitude<12,part.name+" "+mesh.bounds);
                p.Wear(part.code,false);worn++;
            }else{
                p.Place(part.code,part.kind);
                var group=p.Model.transform.parent.GetComponentsInChildren<Transform>().First(x=>x.name=="Prop");
                Check(group.GetComponentsInChildren<Renderer>().All(x=>x.gameObject.layer==30&&x.sharedMaterial&&x.bounds.size.sqrMagnitude<12),part.name+" prop");
                p.ClearProp();props++;
            }
        }
        foreach(var v in new[]{"Eyo_Stocking Stocking_White","Eyo_Stocking Stocking_Stripe","Eyo_Stocking Stocking_Black","Bikini_Panty White","Bikini_Panty Black","Bikini_Bra White","Bikini_Bra Black","Socks Socks_White","Socks Socks_Black"})
           p.VariantFor(v.Split(' ')[0],v.Split(' ')[1]);
        foreach(var clip in p.Extra){
            var played=p.PlayExtra(clip);
            Check(played,clip.id+" "+clip.name);
            if(played)clips++;
            p.Advance(.1f);
            if(clip.name=="Vibrator")Check(Mathf.Abs(p.SampleOffset-.0064965f)<.00002f,"prop delta");
            if(clip.handKeys!=null&&clip.handKeys.Length>0){
                var hand=p.Parts.First(x=>x.name=="PL3196");
                Check(p.Active(hand)==clip.handKeys.Last(k=>k.time<=.1f).active,"hand start "+clip.id);
                p.Advance(1f);
                Check(p.Active(hand)==clip.handKeys.Last(k=>k.time<=1.1f).active,"hand middle "+clip.id);
                p.Advance(1f);
                Check(!p.Active(hand),"hand end "+clip.id);
            }
            if(Enumerable.Range(0,face.sharedMesh.blendShapeCount).Any(i=>clone.GetBlendShapeWeight(i)!=0))expressions++;
            p.Stop();
            Check(Enumerable.Range(0,face.sharedMesh.blendShapeCount).All(i=>clone.GetBlendShapeWeight(i)==0&&face.GetBlendShapeWeight(i)==0),"face reset");
        }
        Check(worn==93&&props==75&&clips==229&&expressions>10,"counts "+worn+" "+props+" "+clips+" "+expressions);
        p.Close();
        Debug.Log("SMPLUS PASS worn="+worn+" props="+props+" variants=9 clips="+clips+" changedFaceAt100ms="+expressions);
    }finally{p.Close();Object.DestroyImmediate(mesh);Object.DestroyImmediate(original);Object.DestroyImmediate(camera.gameObject);}
    VerifyMissions.Run();
 }
}
