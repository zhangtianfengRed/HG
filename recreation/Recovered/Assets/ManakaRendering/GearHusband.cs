using UnityEngine;
using UnityEngine.Animations;
using UnityEngine.Playables;
using UnityEngine.Rendering;

// Manual animation graph shared by walking, greeting and seated rests.
[RequireComponent(typeof(Animator))]
public sealed partial class GearHusband : MonoBehaviour {
    public AnimationClip idle,walk,talkA,talkB;
    public SkinnedMeshRenderer face,hair,body;
    public Vector3 home,window;
    const int Idle=0,Walk=1,TalkA=2,TalkB=3,Sit=4;
    float walkSpeed,strideLength;
    PlayableGraph graph;
    AnimationMixerPlayable mixer;
    int blink,mouth,greeting;
    float pause,speech,clock;
    bool near;
    bool shadowSuppressed;
    ShadowCastingMode faceShadow,hairShadow,bodyShadow;

    void Awake(){
        faceShadow=face.shadowCastingMode;
        hairShadow=hair.shadowCastingMode;
        bodyShadow=body.shadowCastingMode;
        GearLabLook.SetSurface(face,face.sharedMaterials,"Face",true);
        GearLabLook.SetSurface(hair,hair.sharedMaterials,"Hair",true);
        GearLabLook.SetSurface(body,body.sharedMaterials,null,true,new[]{"Skin","Cloth"});
        blink=face.sharedMesh.GetBlendShapeIndex("Fcl_EYE_Close");
        mouth=face.sharedMesh.GetBlendShapeIndex("Fcl_MTH_A");
    }
    void OnEnable(){
        var actor=GetComponent<Animator>();
        actor.fireEvents=false;
        actor.applyRootMotion=false;
        if(!actor.avatar || !actor.avatar.isValid || !actor.isHuman || !idle || !walk || !talkA || !talkB){
            Debug.LogError("丈夫 NPC 缺少人形 Avatar 或动作",this);
            gameObject.SetActive(false);
            return;
        }
        transform.localPosition=home;
        transform.localRotation=Quaternion.Euler(0,90,0);
        ResetPatrol(actor);
        near=false;
        speech=clock=0;
        graph=PlayableGraph.Create("GearLab Husband");
        graph.SetTimeUpdateMode(DirectorUpdateMode.Manual);
        mixer=AnimationMixerPlayable.Create(graph,5);
        Bind(Idle,idle);
        Bind(Walk,walk);
        Bind(TalkA,talkA);
        Bind(TalkB,talkB);
        Bind(Sit,SeatClip?SeatClip:idle);
        if(SeatClip && !SeatClip.isLooping){
            mixer.GetInput(Sit).SetTime(SeatClip.length*.5f);
            mixer.GetInput(Sit).SetSpeed(0);
        }
        // WalkMale advances 1.738 avatar units each one-second cycle.
        strideLength=1.738f*actor.humanScale;
        mixer.SetInputWeight(Idle,1);
        AnimationPlayableOutput.Create(graph,"Resident",actor).SetSourcePlayable(mixer);
        graph.Play();
        graph.Evaluate(0);
    }
    void Bind(int port,AnimationClip clip){
        var source=AnimationClipPlayable.Create(graph,clip);
        source.SetApplyFootIK(port!=Sit);
        graph.Connect(source,0,mixer,port);
    }
    // The painted slab is not in the main-light shadow map. Use the player's
    // actual height, since climbing the stairs does not change the F6 room.
    public void UpdateFloorShadow(Vector3 playerFeet){
        float heightGap=Mathf.Abs(transform.position.y-playerFeet.y);
        SetShadowSuppressed(heightGap>(shadowSuppressed?1.30f:1.60f));
    }
    void SetShadowSuppressed(bool suppress){
        if(shadowSuppressed==suppress)return;
        shadowSuppressed=suppress;
        if(face)face.shadowCastingMode=suppress?ShadowCastingMode.Off:faceShadow;
        if(hair)hair.shadowCastingMode=suppress?ShadowCastingMode.Off:hairShadow;
        if(body)body.shadowCastingMode=suppress?ShadowCastingMode.Off:bodyShadow;
    }
    void OnDisable(){
        SetShadowSuppressed(false);
        if(graph.IsValid())graph.Destroy();
    }
    bool Turn(Vector3 direction,float dt){
        if(direction.sqrMagnitude<.0001f)return true;
        var target=Quaternion.LookRotation(direction);
        transform.localRotation=Quaternion.RotateTowards(transform.localRotation,target,185f*dt);
        return Quaternion.Angle(transform.localRotation,target)<3f;
    }
    public void Tick(Vector3 playerFeet,float dt,CharacterController movablePlayer){
        if(!graph.IsValid() || dt<=0)return;
        dt=Mathf.Min(dt,.1f);
        var before=transform.localPosition;
        int state=Choose(transform.parent.InverseTransformPoint(playerFeet),dt,movablePlayer);

        float blend=1f-Mathf.Exp(-(state==Sit || seatBlend>0?6f:15f)*dt);
        for(int i=0;i<5;i++)
            mixer.SetInputWeight(i,Mathf.Lerp(mixer.GetInputWeight(i),i==state?1f:0f,blend));
        graph.Evaluate(dt);
        AlignSeat(state,dt);
        UpdateFloorShadow(playerFeet);
        if(transform.localPosition!=before)Physics.SyncTransforms();
        clock+=dt;
        if(blink>=0)face.SetBlendShapeWeight(blink,100f*Mathf.Clamp01(1f-Mathf.Abs(clock%3.85f-3.7f)*11f));
        if(mouth>=0)face.SetBlendShapeWeight(mouth,22f*Mathf.Abs(Mathf.Sin(clock*12f))*
            (mixer.GetInputWeight(TalkA)+mixer.GetInputWeight(TalkB)));
    }
}
