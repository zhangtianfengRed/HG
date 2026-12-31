using UnityEngine;

public sealed partial class SourceWardrobe {
    const string ChestChannel="ChestLoad";
    internal const float ChestTravel=.014f;
    bool warnedChestChannels;
    // Figure+0 is baked only on local meshes intersecting the chest fitting
    // region. Inspect the visible piece, not the kit slot or a hidden variant.
    public void FitWalkingLayers(){
        if(WearingChestLayer())stage.FitWalkingPose(joints);
    }
    public void UpdateActionDynamics(bool walking,float dt){
        if(stage==null || !stage.Model)return;
        stage.StepChest(joints,walking,WearingChestLayer(),dt);
        if(!HasFigure || local==null)return;
        // The figure mesh is an imported asset. Switch once, preserving all
        // existing shape weights, even if the user never opened the figure tab.
        if(!previewFigure)EnsureFigure();
        var weight=stage.ChestMotion*(100f/ChestTravel);
        ApplyLoad(body,weight);
        foreach(var owner in local.Sources)
            foreach(var outfit in owner.worn.Values){
                if(outfit.item.floor || outfit.item.slot=="Hair" || outfit.item.slot=="Effect" ||
                   outfit.item.slot=="HandL" || outfit.item.slot=="HandR")continue;
                foreach(var node in outfit.nodes.Values)
                    if(node is SkinnedMeshRenderer skin && skin.enabled && !skin.forceRenderingOff &&
                       skin.gameObject.activeInHierarchy)ApplyLoad(skin,weight);
            }
    }
    void ApplyLoad(SkinnedMeshRenderer skin,Vector3 weight){
        if(!skin || !skin.sharedMesh)return;
        var mesh=skin.sharedMesh;
        int channel=mesh.GetBlendShapeIndex(ChestChannel);
        if(channel<0 && skin!=body && mesh.GetBlendShapeIndex("Figure+0")<0)return;
        if(channel<0 || mesh.GetBlendShapeIndex("ChestSide-")!=channel+5){
            if(!warnedChestChannels)Debug.LogError("本体动作形变通道未正确导入："+mesh.name,skin);
            warnedChestChannels=true;
            return;
        }
        void Pair(int index,float amount){
            skin.SetBlendShapeWeight(index,Mathf.Max(0f,amount));
            skin.SetBlendShapeWeight(index+1,Mathf.Max(0f,-amount));
        }
        Pair(channel,weight.z);
        Pair(channel+2,weight.y);
        Pair(channel+4,weight.x);
    }
    bool WearingChestLayer(){
        if(!HasFigure || local==null)return false;
        foreach(var owner in local.Sources){
            foreach(var outfit in owner.worn.Values){
                if(outfit.item.floor)continue;
                foreach(var part in outfit.nodes){
                    if(!(part.Value is SkinnedMeshRenderer skin) || !skin.enabled ||
                       skin.forceRenderingOff || !skin.gameObject.activeInHierarchy)continue;
                    var item=outfit.item;
                    if(item.slot=="Set" && owner.pieces.TryGetValue(part.Key,out var piece))item=piece;
                    switch(item.slot){
                        case "Shirt":case "Coat":case "Bra":case "Outfit":case "Swimsuit":
                            if(skin.sharedMesh && skin.sharedMesh.GetBlendShapeIndex("Figure+0")>=0)return true;
                            break;
                    }
                }
            }
        }
        return false;
    }
}

public sealed partial class MissionsPreview {
    // Cache the pristine local pose from the imported mannequin. The live
    // player may already be in motion when the wardrobe opens.
    struct FitLink {
        public Transform input,output;
        public Quaternion rest;
        public Vector3 pivot;
        public Quaternion Swing=>input.localRotation*Quaternion.Inverse(rest);
        public void Sample(Quaternion swing){
            output.SetLocalPositionAndRotation(pivot,swing*rest);
        }
    }
    Animator fitModel;
    DynamicBone[] chestSolvers;
    bool chestSampled,chestInitialized;
    Vector3 previousChest;
    Quaternion previousChestRotation;
    float previousChestScale;
    GearActorRig motionRig;
    Vector3 loadVelocity,loadSpeed;
    bool hasLoadVelocity,resetParticles;
    public Vector3 ChestMotion {get;private set;}
    float ChestLoad=>Mathf.Clamp01(ChestMotion.magnitude/SourceWardrobe.ChestTravel);
    public bool MotionHeld=>state!=null && paused;
    public bool ResetDrape {get;private set;}
    bool seekDynamics;
    readonly FitLink[] fitLinks=new FitLink[4];
    bool fitReady;
    static readonly int[] fitPalette={59,60,62,63};
    static readonly string[] fitNames={"Breast_L","Breast_L.001","Breast_R","Breast_R.001"};
    void BindFitLinks(Transform[] joints){
        fitModel=Model;fitReady=false;chestInitialized=chestSampled=false;chestSolvers=null;
        ChestMotion=loadSpeed=Vector3.zero;
        hasLoadVelocity=resetParticles=false;
        var asset=Resources.Load<GameObject>("GearActors/Manaka");
        var template=asset?asset.GetComponent<GearActorRig>():null;
        motionRig=Model.GetComponent<GearActorRig>();
        var rig=motionRig;
        if(!rig || !template || poseLinks==null || joints==null ||
           rig.joints.Length!=template.joints.Length || joints.Length!=78)return;
        // Resolve by actual body palette references. The player has multiple
        // identically named bones in other outfits.
        for(int i=0;i<fitLinks.Length;i++){
            var joint=joints[fitPalette[i]];
            int index=System.Array.IndexOf(rig.joints,joint);
            if(!joint || index<0 || joint.name!=fitNames[i] || template.joints[index].name!=joint.name)return;
            Transform input=null;
            foreach(var pair in poseLinks)if(pair.target==joint){input=pair.source;break;}
            if(!input || input==joint)return;
            var reference=template.joints[index];
            fitLinks[i]=new FitLink{input=input,output=joint,rest=reference.localRotation,pivot=reference.localPosition};
        }
        fitReady=true;
        chestSolvers=rig.chestDynamics;
        if(chestSolvers==null || chestSolvers.Length!=2){chestSolvers=null;return;}
        for(int side=0;side<2;side++){
            var solver=chestSolvers[side];
            var end=joints[61+3*side];
            if(!solver || solver.enabled || solver.m_Root!=fitLinks[side*2].output ||
               !end || end.parent!=fitLinks[side*2+1].output || System.Array.IndexOf(rig.joints,end)<0){
                chestSolvers=null;return;
            }
        }
    }
    // The preview may open mid-stride. Initialize particles from the imported
    // local bind pose, never from an already simulated frame of the player.
    void InitializeChest(Transform[] palette){
        var rig=Model.GetComponent<GearActorRig>();
        var template=Resources.Load<GameObject>("GearActors/Manaka").GetComponent<GearActorRig>();
        for(int i=59;i<=64;i++){
            var joint=palette[i];
            var reference=template.joints[System.Array.IndexOf(rig.joints,joint)];
            joint.SetLocalPositionAndRotation(reference.localPosition,reference.localRotation);
        }
        foreach(var solver in chestSolvers)solver.SetupParticles();
        chestInitialized=true;
    }
    // Measure the acceleration of a point in front of the animated chest.
    // Sampling the pivot alone misses turns and bends about a stationary torso.
    // Motion is independent of the gravity term, including at zero inclination.
    void SampleLoad(Vector3 point,Quaternion frame,bool fitted,float scale,float dt,bool reset){
        const float travel=SourceWardrobe.ChestTravel;
        float tilt=Mathf.InverseLerp(.06f,.97f,Vector3.Dot(frame*Vector3.forward,Vector3.down));
        float lean=tilt*tilt*(3f-2f*tilt)*(fitted ? .72f : .90f);
        var target=Vector3.forward*(travel*lean);
        if(reset){
            ChestMotion=target;
            loadSpeed=Vector3.zero;
            hasLoadVelocity=false;
        }else if(!MotionHeld && dt>0f){
            var velocity=(point-previousChest)/(scale*dt);
            // Delta velocity supplies an impulse. For stepped/baked animation
            // bound it in physical units, independently of the render rate.
            if(hasLoadVelocity){
                var dv=Quaternion.Inverse(frame)*(velocity-loadVelocity);
                loadSpeed-=Vector3.ClampMagnitude(dv,.55f)*(fitted ? .58f : .78f);
            }
            loadVelocity=velocity;
            hasLoadVelocity=true;
            int steps=Mathf.CeilToInt(dt*120f);
            float h=dt/steps;
            for(int i=0;i<steps;i++){
                loadSpeed+=(205f*(target-ChestMotion)-16f*loadSpeed)*h;
                var next=ChestMotion+loadSpeed*h;
                // Remove outward speed at the stop, preserving tangential motion.
                float Limit(float x,float min,float max,ref float speed){
                    float value=Mathf.Clamp(x,min,max);
                    if(value!=x)speed=0f;
                    return value;
                }
                next.x=Limit(next.x,-.009f,.009f,ref loadSpeed.x);
                next.y=Limit(next.y,-travel,travel,ref loadSpeed.y);
                next.z=Limit(next.z,-.005f,travel,ref loadSpeed.z);
                ChestMotion=next;
            }
        }else hasLoadVelocity=false;
    }
    public void StepChest(Transform[] palette,bool walking,bool fitted,float dt){
        ResetDrape=seekDynamics;
        seekDynamics=false;
        if(!Model)return;
        if(fitModel!=Model){
            BindFitLinks(palette);
            if(!motionRig || !motionRig.chestFrame)
                Debug.LogError("本体预制体缺少胸廓参考，请检查 Manaka.gearactor 导入结果。",Model);
            else if(!fitReady || chestSolvers==null)
                Debug.LogWarning("本体胸部关节物理绑定不完整，仍保留动作形变。",Model);
        }
        if(!motionRig || !motionRig.chestFrame)return;
        var chest=motionRig.chestFrame;
        var point=chest.TransformPoint(motionRig.chestPoint);
        var frame=chest.rotation*motionRig.chestBasis;
        float scale=Mathf.Max(.01f,Mathf.Abs(Model.transform.lossyScale.y));
        float moved=(point-previousChest).sqrMagnitude;
        float angle=Quaternion.Angle(previousChestRotation,frame);
        bool jump=!chestSampled || dt>.2f || moved>.16f*scale*scale || angle>50f ||
            Mathf.Abs(previousChestScale-scale)>.03f*scale;
        bool movedWhileHeld=(MotionHeld || dt<=0) && (moved>1e-8f || angle>.05f);
        bool reset=jump || ResetDrape || movedWhileHeld;
        ResetDrape|=chestSampled && jump;
        SampleLoad(point,frame,fitted,scale,dt,reset);
        previousChest=point;previousChestRotation=frame;
        previousChestScale=scale;chestSampled=true;
        // Walking has its own angular input. Always keep the shared motion.
        if(walking){resetParticles=true;return;}
        if(chestSolvers==null)return;
        if(!chestInitialized)InitializeChest(palette);
        reset|=resetParticles;
        resetParticles=false;
        foreach(var solver in chestSolvers)solver.StepPreview(MotionHeld?0:dt,reset);
        if(!fitted)return;
        Quaternion Solved(int i)=>fitLinks[i].output.localRotation*Quaternion.Inverse(fitLinks[i].rest);
        SupportChest(Solved(0),Solved(2),Solved(1),Solved(3));
    }
    Quaternion SupportedSwing(Quaternion delta,float free,float peak){
        float angle=Quaternion.Angle(Quaternion.identity,delta);
        float extra=Mathf.Max(0f,angle-free);
        float limited=extra>0f ? free+extra*(peak-free)/(extra+peak-free) : angle;
        // As the shared deformation takes the load, reduce the independent
        // angular component which depends on garment-specific skin weights.
        float support=1f-.5f*ChestLoad;
        return Quaternion.SlerpUnclamped(Quaternion.identity,delta,support*(angle>free ? limited/angle : 1f));
    }
    public void FitWalkingPose(Transform[] palette){
        if(!Model || poseLinks==null || (current && pose==null))return;
        if(fitModel!=Model)BindFitLinks(palette);
        if(!fitReady)return;
        // Both roots have the same parent axes. A fitted layer couples their
        // movement. Keep independent motion at the tips in their own axes.
        SupportChest(fitLinks[0].Swing,fitLinks[2].Swing,fitLinks[1].Swing,fitLinks[3].Swing);
    }
    void SupportChest(Quaternion left,Quaternion right,Quaternion leftTip,Quaternion rightTip){
        var mean=Quaternion.Slerp(left,right,.5f);
        fitLinks[0].Sample(SupportedSwing(Quaternion.Slerp(left,mean,.65f),1.5f,4f));
        fitLinks[2].Sample(SupportedSwing(Quaternion.Slerp(right,mean,.65f),1.5f,4f));
        fitLinks[1].Sample(SupportedSwing(leftTip,.75f,2f));
        fitLinks[3].Sample(SupportedSwing(rightTip,.75f,2f));
    }
}
