using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

// Owned by the inspection camera. No changes to imported materials or actor hierarchies.
internal sealed class GearLabCinema {
    readonly Camera camera;
    readonly GameObject rig;
    readonly DepthOfField depth;
    readonly Transform backdrop;
    float previousFov;
    readonly Material parquet,originalFloor;
    readonly Renderer studioFloor;
    Renderer previewFloor;
    GearLabHouse.Stage house;
    bool studioWasHidden,previewWasHidden;
    public bool InHouse {get;private set;}
    internal GearLabHouse.Stage House=>InHouse?house:null;
    public string RoomLabel=>house.Label;
    public void ChangeRoom(int delta){if(InHouse)house.Select(delta);}
    public void SetFade(bool enabled){
        if(!InHouse || house.UseFade==enabled)return;
        house.SetFade(enabled);
        camera.fieldOfView=previousFov;
    }
    public void SetHouse(bool active){
        if(InHouse==active)return;
        if(active){
            if(house==null)house=new GearLabHouse.Stage();
            previousFov=camera.fieldOfView;
            house.Select(0);
            if(studioFloor)studioWasHidden=studioFloor.forceRenderingOff;
            if(previewFloor)previewWasHidden=previewFloor.forceRenderingOff;
        }else{
            house.Hide();
            if(camera)camera.fieldOfView=previousFov;
        }
        if(studioFloor)studioFloor.forceRenderingOff=active || studioWasHidden;
        if(previewFloor)previewFloor.forceRenderingOff=active || previewWasHidden;
        if(backdrop)backdrop.gameObject.SetActive(!active);
        InHouse=active;
    }
    Animator tracked;
    Transform leftFoot,rightFoot,leftToe,rightToe;
    public Vector3 PortraitLight {get;private set;}
    public Vector4 ClothWindow {
        get{
            if(!InHouse)return Vector4.zero;
            var p=house.WindowPosition;
            return new Vector4(p.x,p.y,p.z,1f);
        }
    }
    static readonly int LeftContact=Shader.PropertyToID("_LeftContact");
    static readonly int RightContact=Shader.PropertyToID("_RightContact");
    static readonly int Origin=Shader.PropertyToID("_GalleryOrigin");
    public VolumeProfile Profile {get;}

    public GearLabCinema(Camera lens){
        camera=lens;
        Profile=ScriptableObject.CreateInstance<VolumeProfile>();
        Profile.name="GearLab Cinema";
        Profile.Add<Tonemapping>().mode.Override(TonemappingMode.ACES);
        var grade=Profile.Add<ColorAdjustments>();
        grade.postExposure.Override(.08f);
        grade.contrast.Override(1.5f);
        grade.saturation.Override(4f);
        Profile.Add<WhiteBalance>().temperature.Override(-2f);
        Profile.Add<Vignette>().intensity.Override(.17f);
        var bloom=Profile.Add<Bloom>();
        bloom.intensity.Override(.15f);
        bloom.threshold.Override(1.08f);
        bloom.scatter.Override(.58f);
        bloom.highQualityFiltering.Override(true);
        depth=Profile.Add<DepthOfField>();
        depth.mode.Override(DepthOfFieldMode.Bokeh);
        depth.focusDistance.Override(3.1f);
        depth.focalLength.Override(55f);
        depth.aperture.Override(3.5f);

        var stage=Resources.Load<GameObject>("GearLabCinema");
        if(stage){
            rig=Object.Instantiate(stage,camera.transform,false);
            rig.SetActive(false);
            backdrop=rig.transform.Find("Gallery");
        }
        var floor=GameObject.Find("Studio floor");
        var floorShader=Resources.Load<Shader>("shaders/GearLabParquet");
        if(floor)studioFloor=floor.GetComponent<Renderer>();
        if(studioFloor && floorShader && floorShader.isSupported){
            originalFloor=studioFloor.sharedMaterial;
            parquet=new Material(floorShader){name="GearLab Parquet"};
        }

    }
    public void SetActive(bool active){
        if(!active)SetHouse(false);
        if(rig)rig.SetActive(active);
        if(active){
            if(parquet && studioFloor)studioFloor.sharedMaterial=parquet;
        }
        else{
            if(parquet && studioFloor && studioFloor.sharedMaterial==parquet)studioFloor.sharedMaterial=originalFloor;
            if(parquet && previewFloor && previewFloor.sharedMaterial==parquet)previewFloor.sharedMaterial=originalFloor;
            tracked=null;
            previewFloor=null;
        }
    }

    static Vector4 Contact(Transform foot,Transform toe){
        if(!foot)return Vector4.zero;
        Vector3 ankle=foot.position;
        Vector3 p=toe ? Vector3.Lerp(ankle,toe.position,.55f) : ankle;
        float height=toe ? Mathf.Min(ankle.y,toe.position.y) : ankle.y;
        return new Vector4(p.x,p.z,1f-Mathf.SmoothStep(0,1,Mathf.InverseLerp(.09f,.30f,height)),0);
    }
    void UpdateFloor(Animator actor,Vector3 center,Vector3 focus){
        if(tracked!=actor){
            if(InHouse && previewFloor)previewFloor.forceRenderingOff=previewWasHidden;
            tracked=actor;
            leftFoot=rightFoot=leftToe=rightToe=null;
            if(actor && actor.avatar && actor.avatar.isValid && actor.isHuman){
                leftFoot=actor.GetBoneTransform(HumanBodyBones.LeftFoot);
                rightFoot=actor.GetBoneTransform(HumanBodyBones.RightFoot);
                leftToe=actor.GetBoneTransform(HumanBodyBones.LeftToes);
                rightToe=actor.GetBoneTransform(HumanBodyBones.RightToes);
            }
            // MissionsPreview creates a sibling floor, sometimes before cinema is enabled.
            var stage=actor && actor.gameObject.layer==30 ? actor.transform.parent : null;
            var copy=stage ? stage.Find("Floor") : null;
            previewFloor=copy ? copy.GetComponent<Renderer>() : null;
            if(previewFloor && parquet)previewFloor.sharedMaterial=parquet;
            if(InHouse && previewFloor){
                previewWasHidden=previewFloor.forceRenderingOff;
                previewFloor.forceRenderingOff=true;
            }
        }
        var left=Contact(leftFoot,leftToe);
        var right=Contact(rightFoot,rightToe);
        if(InHouse){
            house.Frame(camera,actor,center,focus,left,right);
            return;
        }
        if(!parquet)return;
        parquet.SetVector(Origin,new Vector4(center.x,center.z,0,0));
        parquet.SetVector(LeftContact,left);
        parquet.SetVector(RightContact,right);
    }

    public void Frame(Vector3 center,Vector3 focus,Light key,Animator actor){
        var view=camera.transform;
        UpdateFloor(actor,center,focus);
        if(InHouse && !house.UseFade)house.Resolve(camera,center,previousFov);
        // URP calculates circle of confusion from linear eye depth, not radial distance.
        var point=camera.WorldToViewportPoint(focus);
        bool visible=point.z>camera.nearClipPlane && point.x>=0 && point.x<=1 && point.y>=0 && point.y<=1;
        float z=visible ? point.z : Vector3.Dot(center-view.position,view.forward);
        z=Mathf.Max(.15f,z);
        depth.focusDistance.value=z;
        // Keep the near eye and the far eye legible at minimum orbit distance.
        float wide=Mathf.SmoothStep(0,1,Mathf.InverseLerp(.45f,2.8f,z));
        depth.focalLength.value=Mathf.Lerp(43f,55f,wide);
        depth.aperture.value=Mathf.Lerp(6f,4.2f,wide);
        var yaw=Quaternion.LookRotation(Vector3.ProjectOnPlane(view.forward,Vector3.up),Vector3.up);
        PortraitLight=yaw*Quaternion.Euler(23f,34f,0)*Vector3.back;
        if(key)key.transform.rotation=yaw*Quaternion.Euler(53f,34f,0);
        if(!InHouse && backdrop)backdrop.SetPositionAndRotation(new Vector3(center.x,0,center.z),Quaternion.identity);
    }

    public void Dispose(){
        SetActive(false);
        house?.Dispose();
        if(parquet)Object.Destroy(parquet);
        if(rig)Object.Destroy(rig);
        foreach(var component in Profile.components)if(component)Object.Destroy(component);
        Object.Destroy(Profile);
    }
}
