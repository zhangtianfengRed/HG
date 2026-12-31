using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

// Runtime only. The source Day volume and light are recorded in 渲染/HypnoWorker.
[DisallowMultipleComponent]
public sealed class GearLabLook : MonoBehaviour {
    VolumeProfile profile;
    Volume volume;
    Camera lens;
    UniversalAdditionalCameraData data;
    Light sun;
    Quaternion rotation;
    Color color, ambient;
    LightShadows shadows;
    AmbientMode ambientMode;
    SphericalHarmonicsL2 oldProbe;
    float intensity;
    bool hdr, msaa, post, oldDither;
    AntialiasingMode aa;
    AntialiasingQuality quality;
    bool applied;
    GearLabCinema cinema;
    bool returnToDay,houseUnavailable,houseRequested;
    static readonly string[] cameraModes={"局部淡出","原版避障"};
    int requestedCamera=-1;
    internal GearLabHouse.Stage House=>cinema?.House;
    bool InHouse=>cinema!=null && cinema.InHouse;
    void ToggleHouse(){
        if(!applied)return;
        if(InHouse){
            cinema.SetHouse(false);
            if(returnToDay)SetCinema(false);
            return;
        }
        returnToDay=!Cinematic;
        if(returnToDay)SetCinema(true);
        try{
            cinema.SetHouse(true);
            houseUnavailable=false;
        }catch(System.Exception error){
            Debug.LogException(error);
            houseUnavailable=true;
            if(returnToDay)SetCinema(false);
        }
    }
    void Update(){
        if(requestedCamera>=0){
            if(InHouse)cinema.SetFade(requestedCamera==0);
            requestedCamera=-1;
        }
        // Commit button clicks before LateUpdate, outside the current IMGUI layout.
        if(houseRequested || Input.GetKeyDown(KeyCode.F7)){
            houseRequested=false;
            ToggleHouse();
        }
        else if(InHouse && Input.GetKeyDown(KeyCode.F6))cinema.ChangeRoom(1);
    }
    Quaternion dayDirection;
    static readonly int KeyId=Shader.PropertyToID("_GearLabKey");
    static readonly int SurfaceId=Shader.PropertyToID("_GearLabSurface");
    static readonly int FabricId=Shader.PropertyToID("_GearLabFabric");
    static readonly int FinishId=Shader.PropertyToID("_GearLabFinish");
    static readonly int WindowId=Shader.PropertyToID("_GearLabWindow");
    const int Standard=60,Strong=90;
    public int FormLevel {get;private set;}=Standard;
    public string FormLabel=>FormLevel<0?"原材质":FormLevel==Standard?"标准":FormLevel==Strong?"加强":"自定";
    public void CycleForm(){
        FormLevel=FormLevel<0 ? Standard : FormLevel==Strong ? -1 : Strong;
    }
    public void DrawFormLevel(){
        if(!applied)return;
        if(InHouse){
            GUILayout.BeginHorizontal();
            if(GUILayout.Button("退出住宅  F7"))houseRequested=true;
            if(GUILayout.Button("上一间"))cinema.ChangeRoom(-1);
            GUILayout.Label(cinema.RoomLabel);
            if(GUILayout.Button("下一间  F6"))cinema.ChangeRoom(1);
            GUILayout.EndHorizontal();
            GUILayout.BeginHorizontal();
            GUILayout.Label("镜头",GUILayout.Width(44));
            int mode=House.UseFade?0:1;
            int next=GUILayout.Toolbar(mode,cameraModes,GUILayout.Height(28));
            if(next!=mode)requestedCamera=next;
            GUILayout.EndHorizontal();
        }else if(GUILayout.Button(houseUnavailable?"住宅加载失败 · 重试  F7":"进入住宅  F7"))houseRequested=true;
        if(!Cinematic || FormLevel<0)return;
        GUILayout.BeginHorizontal();
        GUILayout.Label("阴影强度  "+FormLevel,GUILayout.Width(96));
        GUILayout.BeginVertical();
        GUILayout.Space(5);
        FormLevel=Mathf.RoundToInt(GUILayout.HorizontalSlider(FormLevel,0f,100f));
        GUILayout.EndVertical();
        if(GUILayout.Button("重置",GUILayout.Width(52)))FormLevel=Standard;
        GUILayout.EndHorizontal();
    }
    void BeginView(ScriptableRenderContext context,Camera active){
        if(active!=lens || !Cinematic)return;
        House?.BeginView();
        if(FormLevel<0)return;
        // A lower portrait light keeps the cheek and torso readable as the orbit tilts.
        var dir=cinema.PortraitLight;
        Shader.SetGlobalVector(WindowId,cinema.ClothWindow);
        // w = 0 bypasses all studio hooks. The slider occupies [0.5, 1].
        Shader.SetGlobalVector(KeyId,new Vector4(dir.x,dir.y,dir.z,.5f+.005f*FormLevel));
    }
    static void ResetViewLights(){
        GearLabHouse.Stage.EndView();
        Shader.SetGlobalVector(KeyId,Vector4.zero);
        Shader.SetGlobalVector(WindowId,Vector4.zero);
    }
    void EndView(ScriptableRenderContext context,Camera active){
        if(active==lens && Cinematic)ResetViewLights();
    }
    public bool Cinematic {get;private set;}
    public void SetCinema(bool enable){
        if(!applied || enable==Cinematic)return;
        if(cinema==null)cinema=new GearLabCinema(lens);
        Cinematic=enable;
        volume.sharedProfile=enable ? cinema.Profile : profile;
        cinema.SetActive(enable);
        if(enable){
            RenderPipelineManager.beginCameraRendering+=BeginView;
            RenderPipelineManager.endCameraRendering+=EndView;
        }else{
            RenderPipelineManager.beginCameraRendering-=BeginView;
            RenderPipelineManager.endCameraRendering-=EndView;
            ResetViewLights();
        }
        if(!enable && sun)sun.transform.rotation=dayDirection;
    }
    public void Frame(Vector3 center,Vector3 focus,Animator actor){
        if(Cinematic)cinema.Frame(center,focus,sun,actor);
    }
    void OnEnable(){
        lens=GetComponent<Camera>();
        if(!lens || !(GraphicsSettings.currentRenderPipeline is UniversalRenderPipelineAsset))return;
        data=lens.GetUniversalAdditionalCameraData();
        hdr=lens.allowHDR;msaa=lens.allowMSAA;post=data.renderPostProcessing;
        aa=data.antialiasing;quality=data.antialiasingQuality;oldDither=data.dithering;
        lens.allowHDR=true;lens.allowMSAA=true;data.renderPostProcessing=true;
        data.antialiasing=AntialiasingMode.SubpixelMorphologicalAntiAliasing;
        data.antialiasingQuality=AntialiasingQuality.High;data.dithering=true;
        ambientMode=RenderSettings.ambientMode;ambient=RenderSettings.ambientSkyColor;
        oldProbe=RenderSettings.ambientProbe;
        var sh=new SphericalHarmonicsL2();
        float[] coeff={0.284596622f,0.216013789f,0.232582271f,-0.033004351f,-0.0520099029f,0.266456574f,0.0322831832f,-0.0407712907f,-0.0439237505f,0.287817836f,0.23230511f,0.225188434f,-0.0349292532f,-0.0454252176f,0.261124253f,0.0315375105f,-0.040232949f,-0.0412250683f,0.208830535f,0.188265651f,0.141995832f,-0.0156652369f,-0.0309056807f,0.151750609f,0.0189444944f,-0.0238388609f,-0.0207570456f};
        for(int c=0;c<3;c++)for(int i=0;i<9;i++)sh[c,i]=coeff[c*9+i];
        RenderSettings.ambientMode=AmbientMode.Custom;
        RenderSettings.ambientProbe=sh;
        foreach(var light in FindObjectsOfType<Light>()){
            if(light.gameObject.scene!=gameObject.scene || light.type!=LightType.Directional || !light.enabled)continue;
            sun=light;rotation=sun.transform.rotation;intensity=sun.intensity;color=sun.color;shadows=sun.shadows;
            sun.transform.rotation=new Quaternion(.263490f,-.708594f,.330423f,.565056f);
            dayDirection=sun.transform.rotation;
            sun.color=new Color(.990566f,.985894f,.976549f);sun.intensity=1.5f;sun.shadows=LightShadows.Soft;
            break;
        }
        if(!profile){
            profile=ScriptableObject.CreateInstance<VolumeProfile>();
            profile.name="GearLab Day";
            profile.Add<Tonemapping>().mode.Override(TonemappingMode.ACES);
            var grade=profile.Add<ColorAdjustments>();
            grade.postExposure.Override(.64f);grade.contrast.Override(6.2f);grade.saturation.Override(13.3f);
            var balance=profile.Add<WhiteBalance>();
            balance.temperature.Override(-8.2f);balance.tint.Override(0f);
            profile.Add<Vignette>().intensity.Override(.365f);
            var host=new GameObject("GearLab Day Volume"){layer=0};
            host.transform.SetParent(transform,false);
            volume=host.AddComponent<Volume>();volume.isGlobal=true;volume.priority=100;
            volume.sharedProfile=profile;
        }
        volume.enabled=true;applied=true;
    }
    void OnDisable(){
        houseRequested=false;
        if(!applied)return;
        SetCinema(false);
        applied=false;
        if(volume)volume.enabled=false;
        if(lens){lens.allowHDR=hdr;lens.allowMSAA=msaa;}
        if(data){data.renderPostProcessing=post;data.antialiasing=aa;data.antialiasingQuality=quality;data.dithering=oldDither;}
        if(sun){sun.transform.rotation=rotation;sun.color=color;sun.intensity=intensity;sun.shadows=shadows;}
        RenderSettings.ambientProbe=oldProbe;RenderSettings.ambientSkyColor=ambient;RenderSettings.ambientMode=ambientMode;
    }
    void OnDestroy(){
        cinema?.Dispose();
        if(volume)Destroy(volume.gameObject);
        if(profile){foreach(var c in profile.components)if(c)Destroy(c);Destroy(profile);}
    }
    // Use per-renderer overrides to avoid editing existing shared materials, including the avatar.
    public static void ThinLines(Transform actor){
        if(!actor)return;
        foreach(var r in actor.GetComponentsInChildren<Renderer>(true)){
            string role=null;
            for(var p=r.transform;p && p!=actor;p=p.parent)
                if(p.name=="Hair"){role="Hair";break;}
            SetSurface(r,r.sharedMaterials,role,true);
        }
    }
    // x = sheen cutoff (N.H), y = peak, z = dark fill, w = fold response.
    // Decide once per material swap. A disabled reflection often still stores high smoothness.
    static Vector4 FabricResponse(Material mat,string name,string role,out Vector4 finish){
        finish=Vector4.zero;
        if(role=="HandL" || role=="HandR" || role=="Handbat" || role=="Hold" || role=="Tool" ||
           role=="Effect" || role=="Mouth" || role=="Glasses" || role=="Floor")return Vector4.zero;
        float Read(string key)=>mat.HasProperty(key)?mat.GetFloat(key):0f;
        bool reflection=Read("_UseReflection")>.5f;
        if(name.Contains("metal") || name.Contains("金属") || name.Contains("メタル") ||
           (reflection && Read("_Metallic")>.65f &&
            (!mat.HasProperty("_MetallicGlossMap") || !mat.GetTexture("_MetallicGlossMap"))))
            return new Vector4(.94f,.048f,.50f,.35f); // Leave room for the source reflections.
        bool matte=name.Contains("cotton") || name.Contains("棉") || name.Contains("コットン") ||
                   name.Contains("knit") || mat.shader.name.Contains("Fur");
        bool polished=name.Contains("leather") || name.Contains("latex") || name.Contains("rubber") ||
                      name.Contains("皮革") || name.Contains("レザー");
        bool satin=name.Contains("silk") || name.Contains("satin") || name.Contains("丝绸") ||
                   name.Contains("サテン") || name.Contains("シルク");
        bool hosiery=role=="Stockings" || name.Contains("stocking") || name.Contains("pantyhose") ||
                     name.Contains("tights") || name.Contains("丝袜") || name.Contains("ストッキング");
        bool cap=Read("_UseMatCap")>.5f && (!mat.HasProperty("_MatCapBlend") || Read("_MatCapBlend")>0f);
        bool cap2=Read("_UseMatCap2nd")>.5f && (!mat.HasProperty("_MatCap2ndBlend") || Read("_MatCap2ndBlend")>0f);
        // Finish: signed elongation, native highlight ceiling, gain and remaining added sheen.
        // Reduce the synthetic lobe where the supplier already provides light response.
        float extra=(reflection ? .72f : 1f)*(cap ? .78f : 1f)*(cap2 ? .82f : 1f);
        if(!matte && (polished || (!hosiery && !satin && reflection && Read("_Smoothness")>.72f))){
            finish=new Vector4(.24f,.24f,.90f,extra);
            return new Vector4(.951f,.082f,.90f,.85f);
        }
        if(!matte && hosiery){
            finish=new Vector4(.72f,.082f,.52f,extra);
            return new Vector4(.89f,.034f,.89f,.72f);
        }
        if(!matte && (satin || cap || cap2)){
            finish=new Vector4(-.62f,.115f,.62f,extra);
            return new Vector4(.928f,.052f,1f,1f);
        }
        finish=new Vector4(0f,.055f,.42f,extra);
        return new Vector4(.80f,.012f,1f,1f);
    }
    // Per-slot tags allow a single mesh to use separate skin, hair and textile responses.
    // Dynamic wardrobe materials have already received their original-width scaling.
    public static void SetSurface(Renderer r,Material[] list,string role,bool thin=false,string[] slotRoles=null){
        var block=new MaterialPropertyBlock();
        for(int i=0;i<list.Length;i++){
            var mat=list[i];
            if(!mat)continue;
            bool toon=mat.shader.name.IndexOf("lilToon",System.StringComparison.OrdinalIgnoreCase)>=0
                      || mat.shader.name=="Manaka/NTRMaster/FresnelAlpha";
            bool line=thin && mat.HasProperty("_OutlineWidth");
            if(!toon && !line)continue;
            r.GetPropertyBlock(block,i);
            if(block.isEmpty)r.GetPropertyBlock(block);
            if(line)
                block.SetFloat("_OutlineWidth",Width(mat.GetFloat("_OutlineWidth")));
            if(toon){
                // A shared atlas can use the same material on differently lit submeshes.
                string tag=slotRoles!=null && i<slotRoles.Length ? slotRoles[i] : role;
                var name=mat.name.ToLowerInvariant();
                bool eye=name.StartsWith("manuka_eye") || name=="eye" || name.EndsWith("_eye") || name.Contains("eyelash");
                bool face=tag=="Face" || name.Contains("face") || name.Contains("顔");
                bool skin=!face && (tag=="Skin" || name=="body" || name.EndsWith("_body") || name.StartsWith("selestia_body") || name.Contains("肌"));
                bool hair=!face && !skin && (tag=="Hair" || name.Contains("hair") || name.Contains("髪"));
                block.SetVector(SurfaceId,eye ? Vector4.zero : new Vector4(skin?1:0,face?1:0,hair?1:0,1));
                var finish=Vector4.zero;
                block.SetVector(FabricId,eye || face || skin || hair ? Vector4.zero : FabricResponse(mat,name,tag,out finish));
                block.SetVector(FinishId,finish);
            }
            r.SetPropertyBlock(block,i);
        }
    }
    public static float Width(float original)=>Mathf.Min(.024f,Mathf.Max(0,original)*.55f);
}
