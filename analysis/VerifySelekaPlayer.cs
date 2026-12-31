using System;
using System.Linq;
using System.IO;
using UnityEditor;
using UnityEditor.Animations;
using UnityEngine;
using Object=UnityEngine.Object;
public static class VerifySelekaPlayer {
    const string src="Assets/PlayerAdapterFixtures/";
    static void Check(bool b,string msg){if(!b)throw new Exception("PLAYER SOURCE "+msg);}
    static void MakeTestBundle(){
        Directory.CreateDirectory(src);Directory.CreateDirectory("PlayerAdapterOutput");AssetDatabase.Refresh();
        var mat=AssetDatabase.LoadAssetAtPath<Material>(src+"fixture.mat");
        if(!mat){mat=new Material(Shader.Find("Standard"));AssetDatabase.CreateAsset(mat,src+"fixture.mat");}
        var mesh=AssetDatabase.LoadAssetAtPath<Mesh>(src+"fixture.asset");
        if(!mesh){
            mesh=new Mesh();
            mesh.vertices=new[]{Vector3.zero,Vector3.up*.08f,Vector3.right*.08f};
            mesh.triangles=new[]{0,1,2};
            mesh.bindposes=new[]{Matrix4x4.identity};
            mesh.boneWeights=Enumerable.Repeat(new BoneWeight{boneIndex0=0,weight0=1},3).ToArray();
            mesh.RecalculateNormals();mesh.RecalculateBounds();
            AssetDatabase.CreateAsset(mesh,src+"fixture.asset");
        }
        var anim=AssetDatabase.LoadAssetAtPath<AnimatorController>(src+"test.controller");
        if(!anim){
            anim=AnimatorController.CreateAnimatorControllerAtPath(src+"test.controller");
            anim.AddMotion(AssetDatabase.LoadAssetAtPath<AnimationClip>("Assets/Resources/SelekaPack/Motions/Armature_Idle.anim"));
        }
        var names=new[]{"IngameSelestia","OutgameSelestia","Dildo","DroppedCoat"};
        for(int i=0;i<names.Length;i++){
            var go=new GameObject(names[i]);
            if(i<2){
                go.AddComponent<Animator>().runtimeAnimatorController=anim;
                var hand=new GameObject("Hand_R");hand.transform.SetParent(go.transform,false);
                var g=new GameObject("TestMarker");g.transform.SetParent(go.transform,false);
                var r=g.AddComponent<SkinnedMeshRenderer>();r.sharedMesh=mesh;r.bones=new[]{hand.transform};r.rootBone=hand.transform;r.sharedMaterial=mat;
            }else{
                go.AddComponent<MeshFilter>().sharedMesh=mesh;
                go.AddComponent<MeshRenderer>().sharedMaterial=mat;
            }
            PrefabUtility.SaveAsPrefabAsset(go,src+names[i]+".prefab");
            Object.DestroyImmediate(go);
        }
        AssetDatabase.SaveAssets();
        var plan=new AssetBundleBuild{assetBundleName="fixture.bundle",assetNames=names.Select(n=>src+n+".prefab").ToArray()};
        var manifest=BuildPipeline.BuildAssetBundles("PlayerAdapterOutput",new[]{plan},BuildAssetBundleOptions.ChunkBasedCompression,BuildTarget.StandaloneWindows64);
        Check(manifest,"build");
    }
    public static void Run(){
        MakeTestBundle();
        var a=Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>("Assets/SelekaTestRig.prefab"));
        var actor=a.GetComponent<Animator>();
        var original=a.GetComponentsInChildren<Transform>(true).ToDictionary(t=>t,t=>(t.parent,t.localPosition,t.localRotation,t.localScale));
        var cam=new GameObject("view").AddComponent<Camera>();int mask=cam.cullingMask;
        var p=new MissionsPreview();
        var s=new SelekaPlayerSource();
        try{
            Check(!s.Load("Assets/Resources/SelekaPlayerIndex.json")&&s.Rows.Length==75&&s.Rows.Count(x=>x.category=="动作")==13,"catalog only");
            var c=s.Controls;
            Check(c.HasRing,"ring asset load");
            SelekaPlayerSource.Row Row(string category,int id)=>s.Rows.Single(x=>x.category==category&&x.id==id);
            int cases=0;
            foreach(var stocking in s.Rows.Where(x=>x.category=="袜类")){
                c.Choose(stocking);
                foreach(var shoe in s.Rows.Where(x=>x.category=="鞋类")){
                    c.Choose(shoe);
                    Check(c.Active(stocking)&&c.Active(shoe)&&c.StockingMaterial==stocking.id-101,"layer "+stocking.id);
                    Check(c.ShoeIndex==(shoe.id==8?-1:shoe.id==39?0:1),"shoe index");
                    cases++;
                }
            }
            foreach(var row in s.Rows.Where(x=>x.category=="发型")){
                c.Choose(row);
                Check(c.Active(row)&&c.HairIndex==row.id&&s.Rows.Count(t=>t.category=="发型"&&c.Active(t))==1,"hair");
            }
            var item=Row("通用装备",5);var other=Row("通用装备",6);
            c.Choose(item);c.Choose(other);
            Check(c.Active(item)&&c.Active(other),"independent");
            c.Choose(item);Check(!c.Active(item)&&c.Active(other),"toggle");
            int[] order={102,105,101,104,106,108,103,107};
            for(int i=0;i<8;i++){
                var row=Row("动作",order[i]);
                Check(SelekaControls.Hit(row.x/350,-row.y/350)==i,"hit test");
                for(int j=0;j<4;j++){
                    c.Assign(j,i);
                    Check(c.Slot(j)==row&&c.Focus==row&&SelekaControls.Pose(row.id)==row.id-100,"slot assignment");
                }
            }
            Check(SelekaControls.Hit(0,0)==-1&&SelekaControls.Hit(1,1)==-1,"bounds");
            Check(SelekaControls.NextCoat(1)==3&&SelekaControls.NextCoat(3)==6&&SelekaControls.NextCoat(6)==0,"coat");
            c.Clear();Check(c.Focus==null&&c.Slot(0)==null&&!s.Rows.Any(c.Active),"clear");
            Debug.Log("SELEKA INPUT PASS shoe-sock="+cases+" hair=8 slots=32 textures=8 source=original");
            for(int k=0;k<2;k++){
                Check(s.Load("PlayerAdapterOutput/fixture.bundle"),"load "+s.Note);
                Check(s.Parts(0)==1&&s.Parts(1)==1&&s.Props==2&&s.ClipCount==1,"catalog "+s.ClipCount);
                p.Open(actor,cam,null,new GameObject[0],true);
                Check(p.Items.Count==0&&p.Clips.Count==0&&cam.cullingMask==(1<<30),"isolation");
                s.Attach(p);
                for(int i=0;i<2;i++){
                    var g=s.Toggle(i,0);
                    var r=g.GetComponent<SkinnedMeshRenderer>();
                    Check(g.layer==30&&r.bones[0].IsChildOf(p.Model.transform)&&r.sharedMaterial&&r.sharedMesh,"target");
                    Check(!s.Toggle(i,0).activeSelf,"remove");
                }
                Check(s.Display(2).GetComponentInChildren<Renderer>()&&s.Display(3).GetComponentInChildren<Renderer>(),"props");
                Check(s.Play(0),"play");p.Advance(.1f);
                p.Close();s.Close();
                Check(cam.cullingMask==mask&&a.GetComponentsInChildren<Transform>(true).Length==original.Count,"cleanup");
                foreach(var t in original.Keys)Check(original[t].Equals((t.parent,t.localPosition,t.localRotation,t.localScale)),"source "+t.name);
            }
            Debug.Log("PLAYER SOURCE PASS synthetic fixture only, configs=75, props=2, wear=2, clips=1, reload=true, unchanged="+original.Count);
        }finally{p.Close();s.Close();Object.DestroyImmediate(a);Object.DestroyImmediate(cam.gameObject);}
    }
}
