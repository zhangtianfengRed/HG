using System;
using System.Linq;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Playables;
using UnityEngine.Animations;
using Object=UnityEngine.Object;

// A camera-isolated mannequin. Never add components, children or playables to the source actor.
public sealed partial class MissionsPreview {
    const int Layer=30;
    public Animator Model { get; private set; }
    public Renderer[] OriginalHair { get; private set; }=Array.Empty<Renderer>();
    public readonly Dictionary<string,SelestiaOutfit> Items=new Dictionary<string,SelestiaOutfit>();
    public readonly Dictionary<string,AnimationClip> Clips=new Dictionary<string,AnimationClip>();
    GameObject stage;
    Action restorePose;
    Animator driver;
    AnimatorCullingMode oldCulling;
    (Transform source,Transform target)[] poseLinks;
    // Sample the live player after animation. Never write to the original rig.
    public void FollowPlayer(bool moving){
        if(!driver || !Model)return;
        if(moving && current && pose==null){
            // Starting to walk finishes a pending dress/strip instead of losing the user's choice.
            if(switchItem!=null)Set(switchItem,dress);
            Stop();
        }
        var root=driver.transform;
        Model.transform.SetPositionAndRotation(root.position,root.rotation);
        Model.transform.localScale=root.lossyScale;
        if(current && pose==null)return;
        foreach(var pair in poseLinks){
            var src=pair.source;
            var dst=pair.target;
            if(!src || !dst)continue;
            dst.SetLocalPositionAndRotation(src.localPosition,src.localRotation);
            dst.localScale=src.localScale;
        }
    }
    Camera view;
    int oldMask;
    AssetBundle bundle;
    PlayableGraph graph;
    AnimationClipPlayable motion;
    AnimationClip current;
    float switchTime,switchRate=1;
    string switchItem;
    bool dress,repeat,allowRepeat;
    int page;
    float speed=1;
    static readonly string[] sections={"衣柜","穿脱","道具","动作","表情"};
    static readonly string[] order={"Shirt","Skirt","Socks","Shoes","Jacket","Bra","Panty"};
    static readonly string[] extras={"Gathering Animation","Gathering Animation New","Clothes Hold","Small Clothes Hold",
        "Pull Hoodie","Pull Hoodie2","Pull Hoodie Close","Hold Hoodie","Bathrobe Toggle","Bathrobe Toggle Reverse",
        "Dressing Pants Idle","Dressing Shirt Idle","Dressing Shoes Idle","Dressing Socks Idle","Dressing Idle Long","Shirt Strip"};
    static readonly string[] titles={"拾取 1","拾取 2","手持衣物","手持小件","拉开连帽衫 1","拉开连帽衫 2","合上连帽衫",
        "手持连帽衫","浴袍开合","浴袍反向","裤装待机","衬衫待机","鞋子待机","袜子待机","换装长待机","脱衬衫 · 旧版"};
    static void Release(Object obj){
        if(!obj)return;
        if(Application.isPlaying)Object.Destroy(obj);else Object.DestroyImmediate(obj);
    }
    static GameObject Node(string name,Transform parent){
        var go=new GameObject(name){layer=Layer};
        go.transform.SetParent(parent,false);
        return go;
    }
    public void Open(Animator actor,Camera camera,GameObject floor,IEnumerable<GameObject> exclude,bool mannequinOnly=false,bool followOnly=false,
        GameObject hairRoot=null,bool hairHidden=false){
        Close();
        if(!actor || !actor.isHuman || !actor.avatar.isValid)throw new InvalidOperationException("角色 Avatar 无效");
        stage=Node(followOnly?"Wardrobe Preview":mannequinOnly?"Seleka Player Preview":"Secret Missions Preview",null);
        try {
            var source=actor.transform;
            var rig=GearActorRig.Spawn("Manaka",stage.transform);
            var root=rig.gameObject;
            root.name=source.name;
            root.transform.SetPositionAndRotation(source.position,source.rotation);
            root.transform.localScale=source.lossyScale;
            var originals=new Transform[rig.joints.Length];
            originals[0]=source;
            var body=SelestiaOutfit.Body(source);
            var skip=new HashSet<Transform>(exclude.Where(g=>g).Select(g=>g.transform));
            bool Skip(Transform t){
                while(t && t!=source){
                    if(skip.Contains(t)||t.GetComponent<SelestiaOutfit>())return true;
                    t=t.parent;
                }
                return false;
            }
            // Imports can temporarily hide the live Hair root. Preserve the selected
            // style in the copy without enabling inactive alternatives or touching the player.
            bool Visible(Transform t){
                if(t.gameObject.activeInHierarchy)return true;
                if(!hairHidden || !hairRoot || !t.IsChildOf(hairRoot.transform))return false;
                for(;t!=hairRoot.transform;t=t.parent)if(!t.gameObject.activeSelf)return false;
                return !t.parent || t.parent.gameObject.activeInHierarchy;
            }
            var target=SelestiaOutfit.Body(root.transform);
            var pose=new List<(Transform source,Transform target)>();
            for(int i=1;i<rig.joints.Length;i++){
                var parent=originals[rig.parents[i]];
                var dst=rig.joints[i];
                int sibling=rig.siblings[i];
                var src=sibling<parent.childCount?parent.GetChild(sibling):null;
                if(!src || src.name!=dst.name)throw new InvalidOperationException("预览预制体与角色不匹配 "+dst.name);
                originals[i]=src;
                // The prefab simulates its own hair after animation. Never feed
                // already simulated strand rotations back into a second solver.
                if(!dst.IsChildOf(rig.hairRoot)){
                    dst.SetLocalPositionAndRotation(src.localPosition,src.localRotation);
                    dst.localScale=src.localScale;
                    pose.Add((src,dst));
                }
                if(!dst.TryGetComponent<Renderer>(out var copy))continue;
                var from=src.GetComponent<Renderer>();
                if(!from)throw new InvalidOperationException("预览部件已变化 "+dst.name);
                copy.enabled=from==body || (from.enabled && Visible(src) && !Skip(src));
                copy.sharedMaterials=from.sharedMaterials;
                if(from is SkinnedMeshRenderer skin && copy is SkinnedMeshRenderer fitted){
                    if(skin.sharedMesh!=fitted.sharedMesh)throw new InvalidOperationException("预览网格已变化 "+src.name);
                    for(int k=0;k<skin.sharedMesh.blendShapeCount;k++)fitted.SetBlendShapeWeight(k,skin.GetBlendShapeWeight(k));
                }
                if(from.HasPropertyBlock()){
                    var block=new MaterialPropertyBlock();from.GetPropertyBlock(block);copy.SetPropertyBlock(block);
                }
            }
            OriginalHair=rig.hair;
            var rest=rig.joints.Select(t=>(t,pos:t.localPosition,rot:t.localRotation,size:t.localScale)).ToArray();
            restorePose=()=>{
                foreach(var joint in rest){
                    joint.t.localPosition=joint.pos;joint.t.localRotation=joint.rot;joint.t.localScale=joint.size;
                }
            };
            Model=root.GetComponent<Animator>();
            root.SetActive(true);
            Model.avatar=actor.avatar;Model.applyRootMotion=false;Model.fireEvents=false;
            Model.cullingMode=AnimatorCullingMode.AlwaysAnimate;Model.Rebind();
            restorePose();
            if(!Model.isHuman)throw new InvalidOperationException("副本骨架无效");
            if(!mannequinOnly){
                foreach(var prefab in Resources.LoadAll<GameObject>("Missions/Clothes")){
                    var item=Object.Instantiate(prefab,stage.transform).GetComponent<SelestiaOutfit>();
                    item.Bind(target);
                    item.gameObject.SetActive(item.label!="Jacket");
                    Items.Add(item.label,item);
                }
                if(!order.All(Items.ContainsKey))throw new InvalidOperationException("缺少试穿件");
                var bytes=Resources.Load<TextAsset>("Missions/Motions");
                if(bytes)bundle=AssetBundle.LoadFromMemory(bytes.bytes);
                if(bundle)foreach(var c in bundle.LoadAllAssets<AnimationClip>())if(c.humanMotion)Clips.Add(c.name,c);
            }
            if(floor && floor.TryGetComponent<MeshFilter>(out var mf) && floor.TryGetComponent<Renderer>(out var mr)){
                var panel=Node("Floor",stage.transform);
                panel.transform.SetPositionAndRotation(floor.transform.position,floor.transform.rotation);
                panel.transform.localScale=floor.transform.lossyScale;
                panel.AddComponent<MeshFilter>().sharedMesh=mf.sharedMesh;
                panel.AddComponent<MeshRenderer>().sharedMaterials=mr.sharedMaterials;
            }
            if(!mannequinOnly)LoadExtra(target);
            if(!mannequinOnly || followOnly){
                poseLinks=pose.ToArray();
                driver=actor;
                // The preview camera hides the source renderers, but its animator must keep evaluating.
                oldCulling=actor.cullingMode;
                driver.cullingMode=AnimatorCullingMode.AlwaysAnimate;
            }
            view=camera;oldMask=view.cullingMask;view.cullingMask=1<<Layer;
        }catch{Close();throw;}
    }
    public void Close(){
        if(driver)driver.cullingMode=oldCulling;
        driver=null;poseLinks=null;
        Stop();
        if(view)view.cullingMask=oldMask;
        UnloadExtra();
        motionTables.Clear();tempo=1;useStates=true;
        OriginalHair=Array.Empty<Renderer>();
        view=null;Model=null;restorePose=null;page=0;speed=1;
        Items.Clear();Clips.Clear();
        if(bundle)bundle.Unload(true);
        bundle=null;
        if(stage)stage.SetActive(false);
        Release(stage);stage=null;
    }
    public void Set(string key,bool on){
        Wear(Parts.First(x=>x.kind=="base"&&x.name==key).code,on);
    }
    public void Stop(){
        ClearMotion();
        if(graph.IsValid())graph.Destroy();
        rangeStart=rangeEnd=0;switchRate=1;
        current=null;switchItem=null;repeat=false;allowRepeat=false;EndSample();ResetFace();
        if(Model){Model.Rebind();restorePose?.Invoke();}
    }
    public static string ClipName(string key,bool on){
        if(key=="Jacket")return on?"jacket dress":"jacket strip";
        return key+(on?" Dress":" Strip")+(key=="Shirt"?" New":"");
    }
    public bool Play(string name,string item=null,bool on=false){
        if(!Clips.TryGetValue(name,out var clip))return false;
        if(!PlayClip(clip,item,on))return false;
        if(item!=null){
            // The seven dress states run backwards. Keep the visual marker on the clip timeline.
            var wear=ReadMotionTable("Missions")?.states.FirstOrDefault(s=>s.layer==1 && s.clip==name);
            switchRate=wear?.rate??1;
            if(switchRate<0){motion.SetTime(Mathf.Max(0,clip.length-.0001f));graph.Evaluate(0);}
        }else if(extras.Contains(name)){
            var binding=ReadMotionTable("Missions")?.states.FirstOrDefault(s=>s.clip==name);
            if(binding!=null)BindMission(binding.id);
        }
        return true;
    }
    public bool PlayHuman(AnimationClip clip)=>clip && clip.humanMotion && PlayClip(clip,null,false);
    float rangeStart,rangeEnd;
    public float SourceTime=>graph.IsValid()?(float)motion.GetTime():0f;
    public void SetSourceRange(float start,float end){
        if(!current || !graph.IsValid() || start<0 || end<=start || start>=current.length)return;
        rangeStart=start;rangeEnd=Mathf.Min(current.length,end);
        motion.SetTime(start);graph.Evaluate(0);
    }
    public void SetSourceLoop(bool value)=>repeat=value;
    public bool IsPlaying=>current;
    bool PlayClip(AnimationClip clip,string item,bool on){
        Stop();
        if(item!=null){
            // Only reproduce visual switching on this copy. Do not dispatch game callbacks.
            var marker=clip.events.FirstOrDefault(e=>e.functionName=="OnRemovalAnimationEvent");
            if(marker==null)return false;
            switchTime=marker.time;switchItem=item;dress=on;
            Set(item,!on);
        }
        current=clip;allowRepeat=item==null;
        graph=PlayableGraph.Create("Missions mannequin");
        graph.SetTimeUpdateMode(DirectorUpdateMode.Manual);
        motion=AnimationClipPlayable.Create(graph,clip);
        motion.SetApplyFootIK(false);
        AnimationPlayableOutput.Create(graph,"Mannequin",Model).SetSourcePlayable(motion);
        graph.Play();graph.Evaluate(0);
        return true;
    }
    public void Advance(float delta){
        if(!current)return;
        if(HasMotionState){AdvanceMotion(delta);return;}
        float step=delta*speed*switchRate;
        bool loop=allowRepeat && repeat && current.length>0;
        if(!graph.IsValid()){
            poseTime=loop?(poseTime+step)%current.length:Mathf.Min(poseTime+step,current.length);ApplyFace();UpdateSample();return;
        }
        float next=(float)motion.GetTime()+step;
        float end=rangeEnd>rangeStart?rangeEnd:current.length;
        if(loop && next>=end)handIndex=0;
        float time=loop?rangeStart+(next-rangeStart)%(end-rangeStart):Mathf.Clamp(next,rangeStart,Mathf.Max(rangeStart,end-.0001f));
        motion.SetTime(time);graph.Evaluate(0);UpdateHand(time);
        if(switchItem!=null && (switchRate<0?time<=switchTime:time>=switchTime)){Set(switchItem,dress);switchItem=null;}
    }
    public void Draw(ref Vector2 scroll,ref string status)=>DrawCatalog(ref scroll,ref status);
}
