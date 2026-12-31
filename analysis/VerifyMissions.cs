using System;
using System.Linq;
using System.Collections.Generic;
using UnityEditor;
using UnityEngine;
using Object=UnityEngine.Object;
public static class VerifyMissions{
 public static void Run(){
    var original=Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>("Assets/SelekaTestRig.prefab"));
    var actor=original.GetComponent<Animator>();
    var camera=new GameObject("view").AddComponent<Camera>();
    var floor=GameObject.CreatePrimitive(PrimitiveType.Cube);
    var model=SelestiaOutfit.Body(original.transform);
    var rest=original.GetComponentsInChildren<Transform>(true).ToDictionary(x=>x,x=>(x.localPosition,x.localRotation,x.localScale,x.parent,x.name));
    int mask=camera.cullingMask;
    var avatar=actor.avatar;
    var bind=model.sharedMesh.bindposes;
    var preview=new MissionsPreview();
    var baked=new Mesh();
    void Assert(bool ok,string what){if(!ok)throw new Exception(what);}
    void Original(){
        Assert(actor.avatar==avatar && model.sharedMesh.bindposes.SequenceEqual(bind),"avatar");
        Assert(rest.Count==original.GetComponentsInChildren<Transform>(true).Length,"source hierarchy");
        foreach(var t in rest.Keys)Assert(rest[t].Equals((t.localPosition,t.localRotation,t.localScale,t.parent,t.name)),"changed "+t.name);
    }
    int tests=0, moves=0;
    try{
        preview.Open(actor,camera,floor,new GameObject[0]);
        Assert(preview.Model!=actor && preview.Clips.Count==30 && preview.Items.Count==7,"content "+preview.Clips.Count+" "+preview.Items.Count);
        Assert(camera.cullingMask==(1<<30),"mask");
        foreach(var it in preview.Items.Values){
            var r=it.GetComponent<SkinnedMeshRenderer>();
            Assert(r.sharedMaterial.mainTexture!=null && r.sharedMesh.bindposes.SequenceEqual(bind),"garment "+it.label);
            Assert(r.bones.All(b=>b.IsChildOf(preview.Model.transform) && !rest.ContainsKey(b)),"source bone leak");
        }
        foreach(var pair in preview.Clips){
            Assert(preview.Play(pair.Key),"play");
            var b=preview.Model.GetBoneTransform(HumanBodyBones.LeftHand);
            var first=b.position;
            float motion=0;
            for(int i=0;i<7;i++){
                preview.Advance(pair.Value.length/7);
                motion=Mathf.Max(motion,(b.position-first).magnitude);
                foreach(var item in preview.Items.Values){
                    item.gameObject.SetActive(true);
                    item.GetComponent<SkinnedMeshRenderer>().BakeMesh(baked);
                    Assert(baked.vertexCount>0 && baked.bounds.size.sqrMagnitude<7 && baked.bounds.center.sqrMagnitude<9,"bounds "+item.label+" "+pair.Key+" "+baked.bounds);
                    tests++;
                }
            }
            if(motion>.0001f)moves++;
            Original();
        }
        Assert(moves>=20,"insufficient motion "+moves);
        int switches=0;
        foreach(var key in preview.Items.Keys)foreach(var wear in new[]{true,false}){
            var name=MissionsPreview.ClipName(key,wear);
            Assert(preview.Play(name,key,wear),"switch "+name);
            var t=preview.Clips[name].events.First(e=>e.functionName=="OnRemovalAnimationEvent").time;
            preview.Advance(t-.01f);
            Assert(preview.Items[key].gameObject.activeSelf!=wear,"early "+name);
            preview.Advance(.02f);
            Assert(preview.Items[key].gameObject.activeSelf==wear,"late "+name);
            switches++;
        }
        preview.Set("Shoes",true);preview.Set("Socks",true);
        Assert(preview.Items["Shoes"].gameObject.activeSelf&&preview.Items["Socks"].gameObject.activeSelf,"layers");
        preview.Close();Original();Assert(camera.cullingMask==mask,"restore");
        preview.Open(actor,camera,floor,new GameObject[0]); Assert(preview.Clips.Count==30,"reload");
        preview.Close();Original();
        Debug.Log("Missions PASS source unchanged transforms="+rest.Count+" animations=30 movingLeftHand="+moves+" items=7 bakes="+tests+" switches="+switches+" reload=true");
    }finally{preview.Close();Object.DestroyImmediate(baked);Object.DestroyImmediate(original);Object.DestroyImmediate(camera.gameObject);Object.DestroyImmediate(floor);}
 }
}
