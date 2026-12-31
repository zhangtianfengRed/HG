using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using Object=UnityEngine.Object;
public static class VerifySelekaEquipment {
    const string Folder="Assets/StandaloneGearTest/";
    const string Output="PlayerAdapterOutput";
    static void Assert(bool ok,string msg){if(!ok)throw new Exception("ITEM ASSERT "+msg);}
    static void Build(){
        Directory.CreateDirectory(Folder);
        Directory.CreateDirectory(Output);
        AssetDatabase.Refresh();
        var mesh=AssetDatabase.LoadAssetAtPath<Mesh>("Assets/PlayerAdapterFixtures/fixture.asset");
        var mat=AssetDatabase.LoadAssetAtPath<Material>("Assets/PlayerAdapterFixtures/fixture.mat");
        Assert(mesh&&mat,"run VerifySelekaPlayer first");
        var files=new[]{"Accessory_20","master_acce_pantsbaibu1","Shoes_38","Shoes_39","Stocking_103","Accessory_17","Accessory_32","Dildo","DroppedCoat","OtherObject","coatObject","Accessory_4","Accessory_16","Stocking_104"};
        foreach(var file in files){
            var g=new GameObject(file);
            var joint=new GameObject(file=="Accessory_32"||file=="Accessory_4"||file=="Stocking_104"?"NoJoint":"Hand_R");joint.transform.SetParent(g.transform,false);
            for(int i=0;i<(file=="master_acce_pantsbaibu1"?2:1);i++){
                var marker=new GameObject(file=="Accessory_16"?"Selestia_body":"TestMarker"+i);marker.transform.SetParent(joint.transform,false);
                if(file=="Dildo"||file=="DroppedCoat"||file=="Accessory_17"||file=="Accessory_4"){
                    marker.transform.localPosition=Vector3.up*.02f;
                    marker.AddComponent<MeshFilter>().sharedMesh=mesh;
                    marker.AddComponent<MeshRenderer>().sharedMaterial=mat;
                }else{
                    var r=marker.AddComponent<SkinnedMeshRenderer>();
                    r.sharedMesh=mesh;r.bones=new[]{joint.transform};r.rootBone=joint.transform;r.sharedMaterial=mat;
                }
            }
            PrefabUtility.SaveAsPrefabAsset(g,Folder+file+".prefab");
            Object.DestroyImmediate(g);
        }
        AssetDatabase.SaveAssets();
        var plans=new[]{new AssetBundleBuild{assetBundleName="standalone.bundle",assetNames=files.Select(s=>Folder+s+".prefab").ToArray()}};
        Assert(BuildPipeline.BuildAssetBundles(Output,plans,BuildAssetBundleOptions.ChunkBasedCompression,BuildTarget.StandaloneWindows64),"build");
    }
    public static void Run(){
        Build();
        var actor=Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>("Assets/SelekaTestRig.prefab")).GetComponent<Animator>();
        var original=actor.GetComponentsInChildren<Transform>(true).ToDictionary(x=>x,x=>(x.parent,x.localPosition,x.localRotation,x.localScale));
        var body=SelestiaOutfit.Body(actor.transform);
        var mesh=body.sharedMesh;
        var bones=body.bones;
        var avatar=actor.avatar;
        var hand=actor.GetBoneTransform(HumanBodyBones.RightHand);
        var src=new SelekaPlayerSource();
        var baked=new Mesh();
        try{
            for(int pass=0;pass<2;pass++){
                Assert(src.Load(Output+"/standalone.bundle")&&src.Parts(0)==0&&src.Parts(1)==0&&src.Props==2,"standalone without actor");
                Assert(src.AttachCurrent(actor)&&src.IsLive,"attach current");
                var eq=src.Equipment;
                Assert(eq.Items.Count==13,"known items "+eq.Items.Count);
                SelekaEquipment.Part Item(int id)=>eq.Items.Single(p=>p.row!=null&&p.row.id==id);
                var underwear=eq.Toggle(Item(20));
                var r=underwear.GetComponentInChildren<SkinnedMeshRenderer>();
                Assert(!underwear.transform.IsChildOf(actor.transform)&&r.bones[0]==hand&&r.sharedMaterial,"skin");
                r.BakeMesh(baked);var before=baked.bounds.center;
                var prop=eq.Toggle(Item(17)).GetComponentInChildren<MeshRenderer>().transform;
                var saved=hand.localPosition;
                try{
                    hand.localPosition+=Vector3.right*.08f;
                    eq.Follow();r.BakeMesh(baked);
                    Assert((baked.bounds.center-before).sqrMagnitude>.0000001f,"follow skin");
                    Assert(Vector3.Distance(prop.position,hand.TransformPoint(Vector3.up*.02f))<.0001f,"follow rigid");
                }finally{hand.localPosition=saved;}
                Assert(eq.Toggle(Item(5)).GetComponentsInChildren<SkinnedMeshRenderer>().Length==2,"grouped renderers");
                eq.Toggle(Item(103));eq.Toggle(Item(38));eq.Toggle(Item(39));
                Assert(Item(103).Active&&Item(39).Active&&!Item(38).Active&&Item(5).Active,"layers");
                eq.Toggle(Item(-1));
                foreach(var id in new[]{32,4,16,104}){
                bool rejected=false;
                try{eq.Toggle(Item(id));}catch(InvalidOperationException){rejected=true;}
                Assert(rejected&&Item(20).Active&&!Item(id).Active&&Item(103).Active&&Item(-1).Active,"invalid joint, body or replacement "+id);
                }
                var props=eq.Items.Where(p=>p.display).ToArray();
                eq.Toggle(props[0]);eq.Toggle(props[1]);
                Assert(!props[0].Active&&props[1].Active&&Item(-1).Active,"display");
                eq.Toggle(Item(20));Assert(!underwear,"remove");
                src.Close();
                Assert(!prop && !src.IsLive&&eq.Items.Count==0,"release");
                Assert(actor.avatar==avatar&&body.sharedMesh==mesh&&body.bones.SequenceEqual(bones),"original body");
                Assert(original.Count==actor.GetComponentsInChildren<Transform>(true).Length,"hierarchy");
                foreach(var t in original.Keys)Assert(original[t].Equals((t.parent,t.localPosition,t.localRotation,t.localScale)),"transform "+t.name);
            }
            Debug.Log("SELEKA ITEMS PASS synthetic standalone pack only, no donor actors, skin/rigid/multipart/layers/invalid bone/props/reload, original="+original.Count);
        }finally{src.Close();Object.DestroyImmediate(baked);Object.DestroyImmediate(actor.gameObject);}
    }
}
