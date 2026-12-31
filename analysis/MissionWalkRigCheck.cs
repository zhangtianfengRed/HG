using System;
using System.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.Playables;
using UnityEngine.Animations;
using Object=UnityEngine.Object;
public static class MissionWalkRigCheck {
    public static void Run(){
        var rig=Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>("Assets/SelekaTestRig.prefab"));
        var actor=rig.GetComponent<Animator>();
        var clip=AssetDatabase.LoadAssetAtPath<AnimationClip>("Assets/MoveCheckWalk.anim");
        var camera=new GameObject("Move Check").AddComponent<Camera>();
        var mask=camera.cullingMask;
        var preview=new MissionsPreview();
        var mode=actor.cullingMode;
        var original=rig.GetComponentsInChildren<Transform>(true);
        var graph=PlayableGraph.Create("Test real walk");
        var mesh=new Mesh();
        void Check(bool ok,string what){if(!ok)throw new Exception("Walk "+what);}
        try{
            Check(clip&&clip.humanMotion,"source clip");
            var play=AnimationClipPlayable.Create(graph,clip);
            graph.SetTimeUpdateMode(DirectorUpdateMode.Manual);
            AnimationPlayableOutput.Create(graph,"test",actor).SetSourcePlayable(play);
            graph.Play();graph.Evaluate(0);
            preview.Open(actor,camera,null,new GameObject[0]);
            Check(actor.cullingMode==AnimatorCullingMode.AlwaysAnimate,"hidden driver");
            preview.Set("Shoes",true);preview.Set("Socks",true);
            var part=preview.Parts.First(p=>p.kind=="wear"&&p.group=="发型发饰");
            preview.Wear(part.code,true);
            var foot=actor.GetBoneTransform(HumanBodyBones.LeftFoot);
            var other=preview.Model.GetBoneTransform(HumanBodyBones.LeftFoot);
            var first=actor.transform.InverseTransformPoint(foot.position);
            float delta=0,shoeDelta=0;
            Vector3 start=Vector3.zero;
            for(int i=0;i<48;i++){
                if(i==10)Check(preview.Play(MissionsPreview.ClipName("Jacket",true),"Jacket",true),"dress");
                actor.transform.SetPositionAndRotation(new Vector3(i*.01f,.03f,i*.02f),Quaternion.Euler(0,i*2,0));
                play.SetTime(clip.length*i/48.0);graph.Evaluate(0);
                var before=original.Select(t=>(t.localPosition,t.localRotation,t.localScale,t.parent)).ToArray();
                preview.FollowPlayer(true);
                Check(original.Select(t=>(t.localPosition,t.localRotation,t.localScale,t.parent)).SequenceEqual(before),"actor modified");
                Check(Vector3.Distance(foot.position,other.position)<.0001f,"left foot "+i);
                Check(Vector3.Distance(actor.transform.position,preview.Model.transform.position)<.0001f,"root");
                Check(preview.Active(part)&&preview.Items["Shoes"].gameObject.activeInHierarchy&&preview.Items["Socks"].gameObject.activeInHierarchy,"outfit");
                if(i>=10)Check(!preview.IsPlaying&&preview.Items["Jacket"].gameObject.activeSelf,"dress cancelled");
                delta=Mathf.Max(delta,Vector3.Distance(first,actor.transform.InverseTransformPoint(foot.position)));
                var shoe=preview.Items["Shoes"].GetComponent<SkinnedMeshRenderer>();
                shoe.BakeMesh(mesh);if(i==0)start=mesh.vertices[0];
                shoeDelta=Mathf.Max(shoeDelta,Vector3.Distance(start,mesh.vertices[0]));
            }
            Check(delta>.015f&&shoeDelta>.015f,"animation "+delta+" "+shoeDelta);
            Check(preview.Play(MissionsPreview.ClipName("Jacket",false),"Jacket",false),"strip");
            preview.Advance(.1f);preview.FollowPlayer(false);
            Check(preview.IsPlaying,"stationary preview");
            preview.FollowPlayer(true);
            Check(!preview.IsPlaying&&!preview.Items["Jacket"].gameObject.activeSelf,"strip cancelled");
            preview.Close();
            Check(camera.cullingMask==mask&&actor.cullingMode==mode,"close");
            Check(original.SequenceEqual(rig.GetComponentsInChildren<Transform>(true)),"rig");
            preview.Open(actor,camera,null,new GameObject[0],true);
            Vector3 fixedAt=preview.Model.transform.position;
            actor.transform.position+=Vector3.left;
            preview.FollowPlayer(true);
            Check(preview.Model.transform.position==fixedAt,"other source");
            Debug.Log("MISSION RIG PASS frames=48 foot="+delta+" shoe="+shoeDelta+" bones="+original.Length+" dress+strip retained, stationary action, mask, culling, other source");
        }finally{
            preview.Close();graph.Destroy();Object.DestroyImmediate(mesh);
            Object.DestroyImmediate(camera.gameObject);Object.DestroyImmediate(rig);
        }
    }
}
