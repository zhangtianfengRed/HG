using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.Animations;
using UnityEngine.Playables;

public partial class GearLab {
    public float ViewYaw=>angle;
    public bool Previewing=>PreviewPage;
    public bool BlockControls=>actionMenu && (actionMenu.Open || Input.GetKeyDown(KeyCode.E));
    GearActionMenu actionMenu;
    GearLabHouse.Stage room;
    GearFurnitureSpot usingSpot;
    UnityEngine.Object hintTarget;
    string interactionHint;
    Vector3 returnPoint;
    Quaternion returnFacing;
    Collider studioGround;
    bool groundEnabled;
    float oldStep,oldSkin;
    string toast;
    float toastEnd;
    Animator VisibleActor=>PreviewPage && missions.Model?missions.Model:avatar.Animator;
    readonly Dictionary<string,AssetBundle> gesturePacks=new Dictionary<string,AssetBundle>();
    PlayableGraph performance;
    AnimationClipPlayable sample;
    Animator performer;
    AnimationClip actionClip;
    float elapsed,clipStart,clipEnd;
    readonly AnimationClip[] strides=new AnimationClip[4];
    int stride=-1;
    bool strideFailed;
    bool oldEvents,outerPending,showOuter;
    AnimatorCullingMode oldCulling;
    Vector3 savedLocal;
    Quaternion savedRotation,poseRotation;
    Vector3 poseOffset;
    bool aligned,offsetApplied;
    readonly List<string> evidence=new List<string>();
    HashSet<(string,string)> wornNow=new HashSet<(string,string)>(),wornBefore=new HashSet<(string,string)>();
    readonly List<(string key,float until)> removedItems=new List<(string,float)>();
    string sampledKey,clothingKey;
    int previousCoat;
    float clothingTime;
    void CollectEvidence(){
        evidence.Clear();wornNow.Clear();
        if(!PreviewPage && coat){
            if(coat.State>previousCoat){clothingKey="action/coat";clothingTime=1.25f;}
            if(gear.ActiveAction==10004)evidence.Add("action/drop");
            if(gear.ActiveAction==10000)evidence.Add("action/pick");
            if(coat.State<previousCoat){clothingKey="action/close";clothingTime=1.25f;}
            previousCoat=coat.State;
            if(player.State.IsArmAction)evidence.Add(clothingKey=="action/close" && clothingTime>0?"action/close":"action/sleeve");
        }
        if(performance.IsValid() && stride<0 && sampledKey!=null)evidence.Add(sampledKey);
        if(PreviewPage && missions.IsPlaying)missions.ResidentEvidence(evidence);
        if(SourceTab){
            bool dressed=Wardrobe.CollectVisibleOutfit(evidence,wornNow);
            if(tab==ManakaTab && missions.Model && missions.Model.gameObject.activeInHierarchy && !dressed)
                evidence.Add(GearRiskRules.Unclothed);
        }
        if(clothingTime>0 && clothingKey!=null)evidence.Add(clothingKey);
        // Outer layers cover the torso (1), the lower body (2), or both (3).
        // Keep covered pieces in wornNow so putting a coat on never counts as removal.
        int cover=0;
        foreach(var item in wornNow){
            int layer=GearRiskRules.Layer(GearRiskRules.Garment(item.Item1,item.Item2,false));
            if(layer>0)cover|=layer;
        }
        foreach(var item in wornNow){
            string key=GearRiskRules.Garment(item.Item1,item.Item2,false);
            int layer=GearRiskRules.Layer(key);
            if(layer>=0 || (cover & -layer)==0)evidence.Add(key);
        }
        foreach(var item in wornBefore)
            if(!wornNow.Contains(item))removedItems.Add((GearRiskRules.Garment(item.Item1,item.Item2,true),Time.time+2f));
        var swap=wornBefore;wornBefore=wornNow;wornNow=swap;
        for(int i=removedItems.Count-1;i>=0;i--){
            if(removedItems[i].until<=Time.time)removedItems.RemoveAt(i);
            else {
                var key=removedItems[i].key;
                int layer=GearRiskRules.Layer(key);
                if(layer>=0 || (cover & -layer)==0)evidence.Add(key);
            }
        }
    }
    void CheckResident(){
        var husband=room?.Husband;
        if(husband){
            clothingTime=Mathf.Max(0,clothingTime-Time.deltaTime);
            CollectEvidence();
            var actor=VisibleActor;
            bool human=actor && actor.isHuman;
            var chest=human?actor.GetBoneTransform(HumanBodyBones.Chest):null;
            var hips=human?actor.GetBoneTransform(HumanBodyBones.Hips):null;
            var left=human?actor.GetBoneTransform(HumanBodyBones.LeftUpperLeg):null;
            var right=human?actor.GetBoneTransform(HumanBodyBones.RightUpperLeg):null;
            var forward=left && right?Vector3.Cross(right.position-left.position,Vector3.up):Vector3.zero;
            if(forward.sqrMagnitude<.001f)forward=actor?actor.transform.forward:player.transform.forward;
            var feet=player.transform.position;
            husband.Observe(evidence,chest?chest.position:feet+Vector3.up*1.15f,
                hips?hips.position:feet+Vector3.up*.9f,forward.normalized,Time.deltaTime);
        }else GearRiskRules.DebugLine="进入住宅后显示视线判定";
        if(actionMenu)actionMenu.ResidentStatus(husband);
    }
    void InitActions(){
        var ui=Resources.Load<GameObject>("GearActionMenu");
        if(!ui){Debug.LogError("缺少动作面板预制体");return;}
        actionMenu=Instantiate(ui).GetComponent<GearActionMenu>();
        actionMenu.Setup(this,font);
        GearRiskRules.Init(actionMenu.entries);
        adapted.BindMissionActions(actionMenu.entries,e=>Perform(e));
        adapted.BindFaceControls(actionMenu.entries,()=>manualExpression,ClearFaceLayer);
        player.Locomotion.Inspection=this;
        var ground=GameObject.Find("Studio floor");
        if(ground)studioGround=ground.GetComponent<Collider>();
    }
    void ExitRoom(){
        if(room==null)return;
        EndPerformance();
        if(studioGround)studioGround.enabled=groundEnabled;
        var controller=player.CharacterController;
        controller.stepOffset=oldStep;
        controller.skinWidth=oldSkin;
        player.Warp(returnPoint,returnFacing);
        room=null;
    }
    void PlaceInRoom(){
        var current=studioLook?studioLook.House:null;
        if(room!=current){
            ExitRoom();
            if(current==null)return;
            room=current;
            previousCoat=coat?coat.State:0;
            clothingTime=0;wornBefore.Clear();removedItems.Clear();
            if(room.Husband && actionMenu){
                var sit=actionMenu.Find("sit");
                var clip=sit!=null?ResolveClip(sit):null;
                room.Husband.SeatClip=clip && clip.humanMotion?clip:null;
            }
            returnPoint=player.transform.position;
            returnFacing=player.transform.rotation;
            if(studioGround){groundEnabled=studioGround.enabled;studioGround.enabled=false;}
            var controller=player.CharacterController;
            oldStep=controller.stepOffset;oldSkin=controller.skinWidth;
            controller.skinWidth=.018f;
            controller.stepOffset=.235f;
        }
        if(room==null)return;
        if(!room.NeedsPlacement){
            room.SlideDoors(player.transform.position,Time.deltaTime);
            if(room.Husband)room.Husband.Tick(player.transform.position,Time.deltaTime,usingSpot?null:player.CharacterController);
            return;
        }
        EndPerformance();
        if(actionMenu && actionMenu.Open)actionMenu.Toggle();
        player.Warp(room.Place(angle),Quaternion.Euler(0,angle,0));
    }
    void Notify(string text){
        status=toast=text;
        toastEnd=Time.unscaledTime+2.3f;
    }
    bool CanPick=>!PreviewPage && gear.Dropped && Vector3.Distance(player.transform.position,gear.Dropped.transform.position)<2;
    // Resolve the same live target for both the prompt and the F key.
    bool TryInteraction(out GearSlidingDoor door,out GearFurnitureSpot spot){
        var feet=player.transform.position;
        door=room?.NearbyDoor(feet);
        spot=null;
        if(door)return door.CanToggle(feet);
        if(Busy)return false;
        spot=room?.Nearby(feet);
        return spot || CanPick;
    }
    bool ActionInput(){
        RestoreVisual();
        if(!actionMenu)return false;
        if(!player.Locomotion.EditingGearSearch && Input.GetKeyDown(KeyCode.E)){
            actionMenu.Toggle();
            return true;
        }
        if(actionMenu.Open){
            actionMenu.HandleInput();
            return true;
        }
        if(player.Locomotion.EditingGearSearch)return false;
        if(Input.GetKeyDown(KeyCode.Escape))StopAction();
        if(Input.GetKeyDown(KeyCode.F)){
            if(usingSpot)StopAction();
            else if(TryInteraction(out var door,out var spot)){
                if(door){
                    if(door.Toggle(player.transform.position))toastEnd=0;
                }else if(spot)Perform(actionMenu.Find(spot.bed?"bed":"sit"),spot);
                else Pick();
            }else if(door)Notify("请先离开门口再关门");
        }
        return false;
    }
    void UpdateHint(){
        CheckResident();
        ApplyFaceLayer();
        if(!actionMenu || actionMenu.Open)return;
        if(player.Locomotion.EditingGearSearch)actionMenu.Prompt(null,null);
        else if(usingSpot)actionMenu.Prompt(usingSpot,usingSpot.bed?"F   起床        WASD   离开":"F   起身        WASD   离开");
        else if(Time.unscaledTime<toastEnd)actionMenu.Prompt(null,toast);
        else if(TryInteraction(out var door,out var spot)){
            UnityEngine.Object target=door?(UnityEngine.Object)door:spot?(UnityEngine.Object)spot:gear.Dropped;
            if(hintTarget!=target){
                hintTarget=target;
                string label=door?door.label+"门":spot?spot.label:"外套";
                interactionHint="按 F 互动（"+label+"）";
            }
            actionMenu.Prompt(spot,interactionHint);
        }
        else actionMenu.Prompt(null,null);
    }
    public bool ActionTitle(GearActionMenu.Entry e,out string title){
        title=e.title;
        if(e.group!=2)return true;
        if(e.key.StartsWith("wear-",StringComparison.Ordinal)){
            if(tab!=MissionsTab || !missions.Items.TryGetValue(e.key.Substring(5),out var item))return false;
            title=(item.gameObject.activeSelf?"脱下":"穿上")+title;
            return true;
        }
        if(e.key=="outer"){
            if(!SourceTab || !Wardrobe.HasOuter)return false;
            if(Wardrobe.OuterHidden)title="穿回外衣";
            return true;
        }
        if(e.source=="Roxanne")return SourceTab && Wardrobe.CanSwitch(e.key);
        if(e.key=="coat" && coat && coat.State==4)title="放下外套";
        return e.key=="pick"?CanPick:!PreviewPage && coat && !gear.Dropped;
    }
    public void StopAction(){
        ClearFaceLayer();
        EndPerformance();
        if(SourceTab)Wardrobe.StopSelection();
        else if(PreviewPage && missions.Model)missions.Stop();
        toastEnd=0;
    }
    AnimationClip ResolveClip(GearActionMenu.Entry e){
        var supplier=SourceTab?Wardrobe.MotionOwner(e.source):null;
        if(supplier!=null)return supplier.ActionClip(e.file,e.path);
        string file=Path.Combine(Application.streamingAssetsPath,e.source,e.file);
        if(!gesturePacks.TryGetValue(file,out var pack)){
            pack=AssetBundle.LoadFromFile(file);
            if(!pack)return null;
            gesturePacks.Add(file,pack);
        }
        return pack.LoadAsset<AnimationClip>(e.path);
    }
    void ReleaseActions(){
        ClearFaceLayer();
        EndPerformance();
        foreach(var pack in gesturePacks.Values)if(pack)pack.Unload(true);
        gesturePacks.Clear();
        Array.Clear(strides,0,strides.Length);
        strideFailed=false;
    }
    public bool NeedsPage(GearActionMenu.Entry e,out string target){
        target="本体适配";
        return !e.expression && e.group==4 && (e.source=="Missions"?tab!=ManakaTab && tab!=MissionsTab:
            e.linked && (!SourceTab || Wardrobe.MotionOwner(e.source)==null));
    }
    bool LibraryAction(GearActionMenu.Entry e){
        if(e.source=="Missions"){
            if(tab!=ManakaTab && tab!=MissionsTab)SelectPage(ManakaTab);
            if(!missions.Model)throw new InvalidDataException("本体适配未载入");
            missions.PlayMissionAction(e,tab==ManakaTab && adapted.RepeatActions);
            return true;
        }
        var provider=SourceTab?Wardrobe.MotionOwner(e.source):null;
        // A body clip can be retargeted directly. Facial curves, prop tracks and
        // garment channels need their own catalog and the corresponding mesh.
        if(provider==null && e.linked){
            SelectPage(ManakaTab);
            provider=SourceTab?Wardrobe.MotionOwner(e.source):null;
        }
        if(provider!=null && provider.PlayMenuAction(e.id))return true;
        if(e.linked)throw new InvalidDataException("未找到配套衣物或道具");
        return false;
    }
    void StartSample(AnimationClip clip){
        if(!clip || !clip.humanMotion || !VisibleActor || !VisibleActor.isHuman)
            throw new InvalidDataException("缺少匹配的人形动作");
        performer=VisibleActor;actionClip=clip;
        oldEvents=performer.fireEvents;performer.fireEvents=false;
        oldCulling=performer.cullingMode;performer.cullingMode=AnimatorCullingMode.AlwaysAnimate;
        elapsed=clipStart=0;clipEnd=clip.length;
        performance=PlayableGraph.Create("GearLab action");
        performance.SetTimeUpdateMode(DirectorUpdateMode.Manual);
        sample=AnimationClipPlayable.Create(performance,clip);
        sample.SetApplyFootIK(false);
        AnimationPlayableOutput.Create(performance,"Action",performer).SetSourcePlayable(sample);
        performance.Play();
    }
    public void Perform(GearActionMenu.Entry e,GearFurnitureSpot spot=null,GearActionSet set=null,GearActionSet.Part part=null){
        if(e==null || !ActionTitle(e,out string title))return;
        if(!e.expression && Busy){Notify("当前动作结束后再试");return;}
        try{
            if(e.expression){
                SetFaceLayer(e,true);
                Notify(e.faceAt<0?"恢复动作表情":title);
                return;
            }
            if(set!=null && missions.RequestPart(set,part)){
                Notify(set.title+" · "+part.label);return;
            }
            StopAction();
            if(e.group==4 && LibraryAction(e)){
                if(set!=null && part!=null)missions.SelectSetPart(set,part);
                MatchExpression(e,true);Notify(title);return;
            }
            if(e.key.StartsWith("wear-",StringComparison.Ordinal)){
                var key=e.key.Substring(5);
                bool on=!missions.Items[key].gameObject.activeSelf;
                if(!missions.Play(MissionsPreview.ClipName(key,on),key,on))throw new InvalidDataException("缺少穿脱标记");
            }else if(e.key=="pick")Pick();
            else if(e.key=="coat" || e.key=="sleeve" || e.key=="close")
                gear.HandleClothing(e.key=="coat",e.key=="close",e.key=="sleeve");
            else if(e.group==2 && e.key!="outer"){
                Wardrobe.SwitchGarment(e.key);
                clothingKey=GearRiskRules.Key(e);clothingTime=1.5f;
            }
            else{
                StartSample(ResolveClip(e));
                sampledKey=GearRiskRules.Key(e);
                usingSpot=spot;
                MatchExpression(e,false);
                if(e.finish>e.begin && e.begin>=0 && e.begin<clipEnd){
                    clipStart=e.begin;clipEnd=Mathf.Min(clipEnd,e.finish);
                }
                if(e.key=="outer"){outerPending=true;showOuter=Wardrobe.OuterHidden;}
            }
            Notify(title);
        }catch(Exception ex){
            if(!e.expression)EndPerformance();Notify("无法播放 · "+ex.Message);Debug.LogException(ex);
        }
    }
    void RestoreVisual(){
        if(!offsetApplied)return;
        if(performer)performer.transform.SetLocalPositionAndRotation(savedLocal,savedRotation);
        offsetApplied=false;
    }
    void EndPerformance(){
        RestoreVisual();
        if(performance.IsValid())performance.Destroy();
        if(performer){performer.fireEvents=oldEvents;performer.cullingMode=oldCulling;}
        stride=-1;sampledKey=null;
        performer=null;usingSpot=null;actionClip=null;aligned=false;outerPending=false;
    }
    // Sample on the visible animator after FollowPlayer copies the source pose
    // and before the adapted outfits sync. Never move the controller by root motion.
    static readonly string[] strideKeys={"Walk","Run","Crouch_Walk","Crouch_Idle"};
    void MovePose(){
        var loco=player.Locomotion;
        float speed=loco.CurrentMoveSpeed;
        bool travel=speed>.025f && loco.MoveInput.sqrMagnitude>.0001f;
        int next=loco.IsCrouching?(travel?2:3):travel?(loco.IsRunning?1:0):-1;
        if(stride!=next || performer!=VisibleActor){
            if(performer || performance.IsValid())EndPerformance();
        }
        if(next<0 || strideFailed || !actionMenu || !VisibleActor)return;
        try{
            if(stride!=next){
                if(!strides[next])strides[next]=ResolveClip(actionMenu.Find("step-"+strideKeys[next]));
                StartSample(strides[next]);
                stride=next;
            }
            float period=Mathf.Max(.01f,actionClip.length);
            float rate=next==3?1f:speed/Mathf.Max(.01f,next==1?loco.runSpeed:next==2?loco.crouchSpeed:loco.walkSpeed);
            if(next==0){
                // Match the retargeted walk stride without moving the controller by root motion.
                float strideSpeed=Mathf.Abs(actionClip.averageSpeed.z)*performer.humanScale;
                if(strideSpeed>.01f)rate=speed/strideSpeed;
            }
            elapsed=(elapsed+Time.deltaTime*rate)%period;
            sample.SetTime(elapsed);
            performance.Evaluate(0);
        }catch(Exception ex){
            EndPerformance();strideFailed=true;
            Notify("移动动画载入失败");Debug.LogException(ex);
        }
    }
    void AnimateAction(bool moving){
        if(moving || stride>=0){
            if(!moving || (stride<0 && performance.IsValid()))EndPerformance();
            if(moving)MovePose();
            // Resolve the final secondary pose once for body and all visible
            // layers, after the walking clip and before wardrobe synchronization.
            // Include the release frame before standing resumes on the next tick.
            if(tab==ManakaTab)Wardrobe.FitWalkingLayers();
            return;
        }
        if(!performance.IsValid())return;
        if(performer!=VisibleActor || (PreviewPage && missions.IsPlaying)){
            EndPerformance();return;
        }
        float duration=Mathf.Max(.01f,clipEnd-clipStart);
        elapsed+=Time.deltaTime;
        if(outerPending && elapsed>=duration*.54f){
            outerPending=false;
            if(SourceTab)Wardrobe.ShowOuter(showOuter);
        }
        if(!usingSpot && elapsed>=duration){EndPerformance();return;}
        sample.SetTime(clipStart+elapsed%duration);
        performance.Evaluate(0);
        if(!usingSpot)return;
        // Register the sampled pelvis once. The whole visual root moves, while the
        // CharacterController remains at the walkable approach point for a safe exit.
        var visual=performer.transform;
        savedLocal=visual.localPosition;savedRotation=visual.localRotation;
        offsetApplied=true;
        if(!aligned){
            var hip=performer.GetBoneTransform(HumanBodyBones.Hips);
            var target=usingSpot.transform;
            var basis=Quaternion.LookRotation(Vector3.ProjectOnPlane(visual.forward,Vector3.up));
            if(usingSpot.bed){
                var head=performer.GetBoneTransform(HumanBodyBones.Head);
                var left=performer.GetBoneTransform(HumanBodyBones.LeftUpperArm);
                var right=performer.GetBoneTransform(HumanBodyBones.RightUpperArm);
                var spine=head.position-hip.position;
                basis=Quaternion.LookRotation(spine,Vector3.Cross(right.position-left.position,spine));
            }
            var turn=target.rotation*Quaternion.Inverse(basis);
            poseRotation=turn*visual.rotation;
            poseOffset=turn*(visual.position-hip.position)+Vector3.up*(usingSpot.bed?.125f:.096f);
            aligned=true;
        }
        visual.SetPositionAndRotation(usingSpot.transform.position+poseOffset,poseRotation);
    }
}

public sealed partial class MissionsPreview {
    public void ResidentEvidence(List<string> actions){
        if(state!=null && table!=null)actions.Add(GearRiskRules.Motion(table.source,activePart?.menu??state.id));
        else if(MissionSelection!=null)actions.Add(GearRiskRules.Motion("Missions",MissionSelection));
        if(switchItem!=null)actions.Add("action/wear-"+switchItem);
    }
}
