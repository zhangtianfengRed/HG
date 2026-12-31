using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using ExposureUnnoticed2.Object3D.Player.Scripts;
using ExposureUnnoticed2.Object3D.IngameManager;
using System.Linq;
[InitializeOnLoad]
public static class GearLabBuilder {
    const string key="GearLab.Verify";
    const string path="Assets/GearLab.unity";
    static int frames;
    static GearLabBuilder(){ if(SessionState.GetBool(key,false)) EditorApplication.update+=Tick; }
    public static void Build() {
        var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        var lab=new GameObject("Gear Lab").AddComponent<GearLab>();
        var p=(GameObject)PrefabUtility.InstantiatePrefab(AssetReferencer.Catalog.Player);
        lab.player=p.GetComponent<PlayerController>();
        p.transform.position=Vector3.up*.03f;
        var floor=GameObject.CreatePrimitive(PrimitiveType.Cube);
        floor.name="Studio floor";
        floor.transform.localScale=new Vector3(30,.2f,30);
        floor.transform.position=Vector3.down*.1f;
        var mat=AssetDatabase.LoadAssetAtPath<Material>("Assets/GearLabFloor.mat");
        if(!mat) {
            mat=new Material(Shader.Find("Universal Render Pipeline/Lit"));
            mat.color=new Color(.23f,.31f,.37f);
            AssetDatabase.CreateAsset(mat,"Assets/GearLabFloor.mat");
        }
        floor.GetComponent<Renderer>().sharedMaterial=mat;
        lab.view=new GameObject("Inspection Camera").AddComponent<Camera>();
        lab.view.tag="MainCamera";
        lab.view.gameObject.AddComponent<AudioListener>();
        lab.view.clearFlags=CameraClearFlags.SolidColor;
        lab.view.backgroundColor=new Color(.16f,.23f,.29f);
        lab.view.fieldOfView=38;
        lab.view.nearClipPlane=.04f;
        lab.view.transform.position=new Vector3(0,1.15f,3.1f);
        lab.view.transform.LookAt(Vector3.up*.86f);
        RenderSettings.ambientMode=UnityEngine.Rendering.AmbientMode.Flat;
        RenderSettings.ambientLight=new Color(.65f,.67f,.72f);
        var light=new GameObject("Studio key").AddComponent<Light>();
        light.type=LightType.Directional;
        light.transform.rotation=Quaternion.Euler(42,150,0);
        light.shadows=LightShadows.Soft;
        if(!EditorSceneManager.SaveScene(scene,path)) throw new System.Exception("Save failed");
        Verify();
    }
    public static void Verify(){
        EditorSceneManager.OpenScene(path);
        SessionState.SetBool(key,true);
        EditorApplication.update-=Tick;
        EditorApplication.update+=Tick;
        EditorApplication.EnterPlaymode();
    }
    static void Tick(){
        if(!EditorApplication.isPlaying || Time.timeSinceLevelLoad<2f || ++frames<90) return;
        int exit=0;
        try {
            var lab=Object.FindObjectOfType<GearLab>();
            var pc=lab.player;
            if(!pc.IsInitialized || !lab.gear || !lab.coat || !lab.view.isActiveAndEnabled) throw new System.Exception("setup");
            var a=pc.PlayerAvatarObjectReferencer;
            Debug.Log("GearLab player="+pc.transform.position+" costumes="+a.Costumes.Count(x=>x)+" camera="+lab.view.rect);
            var contact=pc.CharacterController.Move(Vector3.down*.025f);
            Debug.Log("GearLab floor contact="+contact+" grounded="+pc.CharacterController.isGrounded);
            if(Mathf.Abs(pc.transform.position.y)>.05f || (contact & CollisionFlags.Below)==0) throw new System.Exception("floor");
            foreach(var item in AssetReferencer.Catalog.MItem.records)
                if(!lab.Buy(item.Type) || lab.gear.Count(item.Type)<1) throw new System.Exception("buy "+item.Type);
            foreach(var o in a.Costumes.Concat(a.CosplayControllers.SelectMany(x=>x.parts))) {
                if(!o) continue;
                lab.Equip(o,true);
                if(!o.activeInHierarchy) throw new System.Exception(o.name);
                lab.Equip(o,false);
            }
            var slots=a.CosplayControllers[2].parts.Where(x=>x.name.StartsWith("Selestia_costume_stocking (")).ToArray();
            foreach(var slot in slots) {
                lab.Equip(slot,true);
                if(!slot.activeInHierarchy || slots.Count(x=>x.activeInHierarchy)!=1) throw new System.Exception("stocking overlap");
            }
            Debug.Log("GearLab exclusive stockings PASS");
            lab.ResetLab();
            foreach(var outfit in pc.GetComponentsInChildren<SelestiaOutfit>(true)) {
                outfit.gameObject.SetActive(true);
                var renderer=outfit.GetComponent<SkinnedMeshRenderer>();
                var baked=new Mesh();
                renderer.BakeMesh(baked);
                if(!renderer.gameObject.activeInHierarchy || baked.vertexCount==0 || !(baked.bounds.size.sqrMagnitude>0) || renderer.bones.Length!=renderer.sharedMesh.bindposes.Length) throw new System.Exception("Imported outfit binding");
                Debug.Log("Imported outfit PASS "+outfit.label+" vertices="+baked.vertexCount+" bones="+renderer.bones.Length);
                Object.Destroy(baked);
                outfit.gameObject.SetActive(false);
            }
            GearChecks.Run(pc);
            Debug.Log("GearLab PASS");
        } catch(System.Exception ex) {Debug.LogException(ex);exit=1;}
        SessionState.SetBool(key,false);
        EditorApplication.update-=Tick;
        EditorApplication.Exit(exit);
    }
}





