// Verification only. Run in a separate project via stage_mission_movement.py.
using System;
using System.Linq;
using System.Reflection;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using ExposureUnnoticed2.Object3D.Player.Scripts;
using Object=UnityEngine.Object;

[InitializeOnLoad]
public static class MissionMovementCheck {
    const string Token="GearLab.MoveCheck";
    const BindingFlags Private=BindingFlags.NonPublic | BindingFlags.Instance;
    static GearLab lab;
    static MissionsPreview preview;
    static Animator actor;
    static PlayerLocomotion loco;
    static AnimatorCullingMode oldMode;
    static Transform[] rig;
    static Mesh mesh;
    static int mask,frames,last=-1;
    static float running,walk,maxFoot;
    static Vector3 origin,foot,afterWalk,paused,runStart;
    static GameObject extra;
    static double start;
    static MissionMovementCheck(){
        if(SessionState.GetBool(Token,false))Enable();
    }
    static void Enable(){
        start=EditorApplication.timeSinceStartup;
        EditorApplication.update-=Step;EditorApplication.update+=Step;
    }
    public static void Run(){
        EditorSceneManager.OpenScene("Assets/GearLab.unity");
        SessionState.SetBool(Token,true);
        Enable();
        EditorApplication.EnterPlaymode();
    }
    static void Require(bool ok,string why){if(!ok)throw new Exception("MOVE CHECK "+why);}
    static void Page(int tab)=>typeof(GearLab).GetMethod("SelectPage",Private).Invoke(lab,new object[]{tab});
    static void InputState(Vector2 axes,bool run=false,bool crouch=false){
        PlayerLocomotion.TestMode=true;PlayerLocomotion.TestMove=axes;
        PlayerLocomotion.TestRun=run;PlayerLocomotion.TestCrouch=crouch;
    }
    static void Finish(int exit){
        PlayerLocomotion.TestMode=false;
        EditorApplication.update-=Step;
        SessionState.EraseBool(Token);
        Time.captureFramerate=0;
        EditorApplication.Exit(exit);
    }
    static void Step(){
        try{
            if(EditorApplication.timeSinceStartup-start>155)throw new Exception("MOVE TIMEOUT frame "+frames);
            if(!EditorApplication.isPlaying || Time.frameCount==last || Time.timeSinceLevelLoad<.65f)return;
            last=Time.frameCount;
            if(frames==0){
                Time.captureFramerate=60;
                lab=Object.FindObjectOfType<GearLab>();
                Require(lab&&lab.gear&&lab.player.IsInitialized,"GearLab not initialized");
                loco=lab.player.Locomotion;actor=lab.player.PlayerAvatarObjectReferencer.Animator;
                mask=lab.view.cullingMask;oldMode=actor.cullingMode;
                rig=actor.GetComponentsInChildren<Transform>(true);
                mesh=SelestiaOutfit.Body(actor.transform).sharedMesh;
                preview=(MissionsPreview)typeof(GearLab).GetField("missions",Private).GetValue(lab);
                Page(6);
                Require(preview.Model&&preview.Model!=actor&&actor.cullingMode==AnimatorCullingMode.AlwaysAnimate,"open");
                preview.Set("Shoes",true);preview.Set("Socks",true);
                var part=preview.Parts.First(p=>p.kind=="wear"&&p.group=="发型发饰");
                preview.Wear(part.code,true);
                extra=preview.Fitted(part).gameObject;
                origin=lab.player.transform.position;
                foot=actor.transform.InverseTransformPoint(actor.GetBoneTransform(HumanBodyBones.LeftFoot).position);
                InputState(Vector2.up);
            }
            if(frames>2&&frames<191){
                var a=actor.transform;var c=preview.Model.transform;
                Require(Vector3.Distance(a.position,c.position)<.001f && Quaternion.Angle(a.rotation,c.rotation)<.06f,"root "+frames);
                var l=actor.GetBoneTransform(HumanBodyBones.LeftFoot);
                var r=preview.Model.GetBoneTransform(HumanBodyBones.LeftFoot);
                Require(Vector3.Distance(l.position,r.position)<.002f,"foot "+frames+" "+l.position+" "+r.position);
                if(frames<58)maxFoot=Mathf.Max(maxFoot,Vector3.Distance(foot,a.InverseTransformPoint(l.position)));
                Require(preview.Items["Shoes"].gameObject.activeInHierarchy&&preview.Items["Socks"].gameObject.activeInHierarchy&&extra.activeInHierarchy,"worn "+frames);
                var target=lab.player.transform.position+Vector3.up*.86f;
                Require(Vector3.Angle(lab.view.transform.forward,target-lab.view.transform.position)<.15f,"camera "+frames);
            }
            if(frames==58){
                afterWalk=lab.player.transform.position;
                walk=Vector3.Distance(origin,afterWalk);
                Require(walk>.45f&&maxFoot>.018f,"walk "+walk+" foot="+maxFoot);
                Require(preview.Play(MissionsPreview.ClipName("Jacket",true),"Jacket",true),"start dress");
                InputState(Vector2.right);
            }
            if(frames==74){
                Require(!preview.IsPlaying&&preview.Items["Jacket"].gameObject.activeSelf,"finish jacket");
                Require(loco.IsStrafe&&lab.player.transform.position.x>afterWalk.x+.12f,"strafe");
                runStart=lab.player.transform.position;
                InputState(Vector2.up,true);
            }
            if(frames==132){
                running=Vector3.Distance(runStart,lab.player.transform.position);
                Require(loco.IsRunning&&running>walk*1.4f,"run "+running+" walk="+walk);
                InputState(Vector2.left,false,true);
            }
            if(frames==147){
                Require(loco.IsCrouching&&loco.CurrentMoveSpeed>0,"crouch");
                loco.EditingGearSearch=true;
                typeof(GearLab).GetField("visible",Private).SetValue(lab,false);
                InputState(Vector2.down);
            }
            if(frames==156){
                Require(!loco.EditingGearSearch,"unblock after panel hide");
                InputState(Vector2.zero);
            }
            if(frames==162)paused=lab.player.transform.position;
            if(frames==175){
                Require(Vector3.Distance(paused,lab.player.transform.position)<.005f,"standing drift");
                InputState(Vector2.down);
            }
            if(frames==191){
                Require(lab.player.transform.position.z<paused.z-.1f,"backward");
                InputState(Vector2.zero);
                Page(0);
                Require(!loco.IsStrafe&&!preview.Model&&lab.view.cullingMask==mask&&actor.cullingMode==oldMode,"close");
                Require(rig.SequenceEqual(actor.GetComponentsInChildren<Transform>(true))&&mesh==SelestiaOutfit.Body(actor.transform).sharedMesh,"source hierarchy");
            }
            if(frames==198)Page(6);
            if(frames==202){
                Require(preview.Model&&Vector3.Distance(actor.transform.position,preview.Model.transform.position)<.001f,"reopen");
                Page(0);
                Debug.Log("MISSION MOVE PASS GearLab play mode, walk="+walk+" run="+running+" foot="+maxFoot+" strafe/back/crouch/dress/camera/reopen/rig="+rig.Length);
                Finish(0);return;
            }
            frames++;
        }catch(Exception e){Debug.LogException(e);Finish(1);}
    }
}
