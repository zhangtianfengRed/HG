using UnityEngine;
using UnityEngine.Playables;
using System;
using System.Linq;
using System.Collections.Generic;
using Object=UnityEngine.Object;

// Supplementary player-only catalog. All object creation and playback stay on the isolated stage.
public sealed partial class MissionsPreview {
    const string Prefix="MissionsPlus/";
    [Serializable] public class Part {public string name,code,label,group,kind,source,joint;public int[] slots;}
    [Serializable] class Variant {public string code,name,tex;}
    [Serializable] class Inventory {public Part[] parts;public Variant[] variants;}
    [Serializable] public class HandKey {public float time;public bool active;}
    [Serializable] public class ClipInfo {public string name,category,state,id,slot;public int[] bindings;public HandKey[] handKeys;public float[] zCurve;}
    [Serializable] class MotionList {public ClipInfo[] clips;}
    public Part[] Parts=>inventory.parts;
    public ClipInfo[] Extra=>extra;
    Inventory inventory;
    ClipInfo[] extra;
    AssetBundle extraBundle,armFitBundle;
    SkinnedMeshRenderer mannequinBody;
    readonly Dictionary<string,SelestiaOutfit> fitted=new Dictionary<string,SelestiaOutfit>();
    readonly Dictionary<string,string> chosenColors=new Dictionary<string,string>();
    readonly Dictionary<string,GameObject> objects=new Dictionary<string,GameObject>();
    string propCode,propKind;
    int section,clipGroup;
    string filter="";
    public bool EditingSearch {get;private set;}
    static readonly string[] groups={"内衣","鞋袜","上装","下装","泳装浴衣","配饰","兔装","泳装附加","发型发饰","其他节点","已穿"};
    string[] categories,categoryLabels;
    static bool Wearable(Part p)=>p.kind=="base"||p.kind=="wear";
    public bool Active(Part p)=>fitted.TryGetValue(p.name,out var outfit)&&outfit.gameObject.activeSelf;
    public SelestiaOutfit Fitted(Part p)=>fitted[p.name];
    void LoadExtra(SkinnedMeshRenderer body){
        mannequinBody=body;
        inventory=JsonUtility.FromJson<Inventory>(Resources.Load<TextAsset>(Prefix+"Wardrobe").text);
        extra=JsonUtility.FromJson<MotionList>(Resources.Load<TextAsset>(Prefix+"Clips").text).clips;
        categories=new[]{"换装与拾取","特殊互动"}.Concat(extra.Where(x=>x.bindings.Contains(95)&&x.category!="特殊互动").Select(x=>x.category).Distinct().OrderBy(x=>x)).ToArray();
        categoryLabels=categories.Select(x=>x=="其他角色动作"?"其他姿势":x=="拍照与表情姿势"?"拍照姿势":x).ToArray();
        foreach(var part in Parts.Where(x=>x.kind=="base"))fitted.Add(part.name,Items[part.name]);
        section=0;clipGroup=1;filter="";
        SetupFace();
    }
    void UnloadExtra(){
        ClearProp();ClearFace();
        fitted.Clear();chosenColors.Clear();
        mannequinBody=null;inventory=null;extra=null;
        if(extraBundle)extraBundle.Unload(true);
        extraBundle=null;
        if(armFitBundle)armFitBundle.Unload(true);
        armFitBundle=null;
    }
    SelestiaOutfit Get(Part part){
        if(fitted.TryGetValue(part.name,out var cached))return cached;
        var path=part.group=="发型发饰" && part.name!="PL3414"?"GearActors/Missions/":Prefix+"Items/";
        var prefab=Resources.Load<GameObject>(path+part.name);
        if(!prefab)throw new InvalidOperationException("无法加载 "+part.name);
        var next=Object.Instantiate(prefab,stage.transform).GetComponent<SelestiaOutfit>();
        next.Bind(mannequinBody);next.gameObject.SetActive(false);
        fitted[part.name]=next;
        return next;
    }
    public void Wear(string code,bool on){
        var selected=Parts.Where(p=>Wearable(p)&&p.code==code).ToArray();
        if(selected.Length==0)throw new ArgumentException(code);
        if(on){
            foreach(var part in selected)Get(part);
            var slots=selected[0].slots;
            foreach(var p in Parts.Where(p=>Wearable(p)&&p.code!=code&&Active(p))){
                if(p.slots.Intersect(slots).Any() || (p.group=="发型发饰"&&selected[0].group==p.group&&p.name!="PL3414"&&selected[0].name!="PL3414") || (p.code=="Eyo_Jacket"&&code=="Eyo_Shirt") || (p.code=="Eyo_Shirt"&&code=="Eyo_Jacket")||
                    (p.group=="道具"&&selected[0].group=="道具"&&p.joint==selected[0].joint))
                    fitted[p.name].gameObject.SetActive(false);
            }
        }
        foreach(var part in selected)if(fitted.TryGetValue(part.name,out var obj))obj.gameObject.SetActive(on);
        bool hair=Parts.Any(x=>x.group=="发型发饰"&&x.name!="PL3414"&&Active(x));
        foreach(var r in OriginalHair)if(r)r.forceRenderingOff=hair;
    }
    public void VariantFor(string code,string name){
        var v=inventory.variants.First(x=>x.code==code&&x.name==name);
        var tex=Resources.Load<Texture2D>(Prefix+"Textures/"+System.IO.Path.GetFileNameWithoutExtension(v.tex));
        if(!tex)throw new InvalidOperationException(v.tex);
        Wear(code,true);
        foreach(var p in Parts.Where(p=>p.code==code&&Wearable(p))){
            var r=Get(p).GetComponent<Renderer>();
            var block=new MaterialPropertyBlock();
            r.GetPropertyBlock(block);block.SetTexture("_MainTex",tex);r.SetPropertyBlock(block);
        }
        chosenColors[code]=name;
    }
    public void ClearProp(){
        foreach(var obj in objects.Values)if(obj){obj.SetActive(false);Release(obj);}
        objects.Clear();propCode=null;propKind=null;
    }
    public void Place(string code,string kind){
        ClearProp();
        var list=Parts.Where(p=>p.kind==kind&&p.code==code).ToArray();
        if(list.Length==0)throw new ArgumentException(code);
        var group=Node("Prop",stage.transform);
        objects.Add(code,group);
        foreach(var part in list){
            var obj=Object.Instantiate(Resources.Load<GameObject>(Prefix+"Items/"+part.name),group.transform);
            obj.layer=Layer;
        }
        var bounds=group.GetComponentsInChildren<Renderer>().Select(x=>x.bounds).Aggregate((a,b)=>{a.Encapsulate(b);return a;});
        if(kind=="hold"){
            var hand=Model.GetBoneTransform(HumanBodyBones.RightHand);
            group.transform.SetParent(hand,false);
            group.transform.localPosition=-bounds.center;
        }else{
            var at=Model.transform.position+Model.transform.right*.47f+Model.transform.forward*.24f;
            at.y=.006f;
            group.transform.position=at-new Vector3(bounds.center.x,bounds.min.y,bounds.center.z);
        }
        propCode=code;propKind=kind;
    }
    public AnimationClip LoadClip(ClipInfo info){
        string path="assets/probeslots/"+info.slot+".anim";
        if(driver && inventory==null && (info.id=="sharedassets1.assets:390" || info.id=="sharedassets1.assets:499")){
            if(!armFitBundle){
                var bytes=Resources.Load<TextAsset>(Prefix+"ArmFit");
                if(bytes)armFitBundle=AssetBundle.LoadFromMemory(bytes.bytes);
            }
            var fittedClip=armFitBundle?armFitBundle.LoadAsset<AnimationClip>(path):null;
            if(fittedClip && fittedClip.name==info.name)return fittedClip;
            Debug.LogWarning("手臂修正包不可用，沿用原动作 "+info.name);
        }
        if(!extraBundle)extraBundle=AssetBundle.LoadFromMemory(Resources.Load<TextAsset>(Prefix+"ExtraClips").bytes);
        if(!extraBundle)throw new InvalidOperationException("无法载入角色动画包");
        var clip=extraBundle.LoadAsset<AnimationClip>(path);
        if(!clip||clip.name!=info.name)throw new InvalidOperationException(info.id);
        return clip;
    }
    public string MissionSelection {get;private set;}
    // Both entry points use the existing Manaka preview and its manual clock.
    // Do not populate Items, fit a starter outfit or recapture the avatar.
    public void PlayMissionAction(GearActionMenu.Entry entry,bool loop){
        if(!Model || entry.source!="Missions" || entry.group!=4 || entry.expression)
            throw new InvalidOperationException("无效的任务动作");
        try{
            if(extra==null){
                mannequinBody=SelestiaOutfit.Body(Model.transform);
                extra=JsonUtility.FromJson<MotionList>(Resources.Load<TextAsset>(Prefix+"Clips").text).clips
                    .Where(c=>c.category!="其他角色动作").ToArray();
            }
            if(entry.key.StartsWith("extra-",StringComparison.Ordinal)){
                var info=Array.Find(extra,c=>c.slot==entry.id && c.category!="其他角色动作");
                if(info==null || !PlayExtra(info))throw new InvalidOperationException(entry.title);
            }else{
                if(!extras.Contains(entry.id))throw new InvalidOperationException(entry.title);
                if(!bundle){
                    bundle=AssetBundle.LoadFromMemory(Resources.Load<TextAsset>("Missions/Motions").bytes);
                    if(!bundle)throw new InvalidOperationException("无法载入穿搭动作");
                    foreach(var c in bundle.LoadAllAssets<AnimationClip>())
                        if(c.humanMotion && extras.Contains(c.name))Clips[c.name]=c;
                }
                if(!Play(entry.id))throw new InvalidOperationException(entry.title);
                MissionSelection=entry.id;
            }
            SetSourceLoop(loop);
        }catch{Stop();throw;}
    }
    SelestiaOutfit MotionProp(string number,bool on){
        string name="PL"+number;
        if(inventory!=null){
            Wear("level2:"+number,on);
            return fitted.TryGetValue(name,out var worn)?worn:null;
        }
        // Only temporary props belong to this cache in local mode. The shared
        // wardrobe owns clothing and hair visibility, including on interruption.
        if(!fitted.TryGetValue(name,out var prop)){
            if(!on)return null;
            prop=Get(new Part{name=name});
            foreach(var r in prop.GetComponentsInChildren<Renderer>(true))
                GearLabLook.SetSurface(r,r.sharedMaterials,"Tool",true);
        }
        prop.gameObject.SetActive(on);
        return prop;
    }
    public bool PlayExtra(ClipInfo info){
        var clip=LoadClip(info);
        if(!clip.humanMotion){
            if(!PlayLocal(info,clip))return false;
            MissionSelection=info.slot;
            return true;
        }
        if(!PlayClip(clip,null,false))return false;
        MissionSelection=info.slot;
        if(info.category=="手机")MotionProp("922",true);
        BindMission(info.id);
        if(info.handKeys!=null&&info.handKeys.Length>0){
            handKeys=info.handKeys;handIndex=0;UpdateHand(SourceTime);
        }
        return true;
    }
    HandKey[] handKeys;
    int handIndex;
    void UpdateHand(float time){
        if(handKeys==null)return;
        int previous=handIndex;
        while(handIndex>0 && time<handKeys[handIndex-1].time)handIndex--;
        while(handIndex<handKeys.Length && time>=handKeys[handIndex].time)handIndex++;
        if(previous!=handIndex || handIndex==0)MotionProp("3196",handIndex>0 && handKeys[handIndex-1].active);
    }
    // PL3388 is rigidly weighted to palette index zero. Offset just the prefab's
    // skinning reference, keeping the shared mesh and the preview skeleton intact.
    Transform sampleProp;
    Transform sampleJoint;
    float[] sampleZ;
    SkinnedMeshRenderer propRenderer;
    public float SampleOffset {get;private set;}
    void BeginSample(ClipInfo info){
        propRenderer=MotionProp("3388",true).GetComponent<SkinnedMeshRenderer>();
        var palette=propRenderer.bones;
        sampleJoint=palette[0];
        sampleProp=propRenderer.transform;
        sampleProp.SetParent(sampleJoint,false);
        palette[0]=sampleProp;
        propRenderer.bones=palette;
        sampleZ=info.zCurve;
    }
    void UpdateSample(){
        if(!sampleProp)return;
        float t=poseTime;
        SampleOffset=((sampleZ[0]*t+sampleZ[1])*t+sampleZ[2])*t;
        sampleProp.localPosition=sampleJoint.InverseTransformVector(mannequinBody.transform.TransformVector(Vector3.forward*SampleOffset));
    }
    void EndSample(){
        MissionSelection=null;
        if(sampleProp && propRenderer && mannequinBody){
            var palette=propRenderer.bones;
            palette[0]=sampleJoint;
            propRenderer.bones=palette;
            sampleProp.SetParent(mannequinBody.transform,false);
            sampleProp.localPosition=Vector3.zero;
        }
        sampleProp=null;sampleJoint=null;propRenderer=null;sampleZ=null;SampleOffset=0;
        if(inventory==null){
            foreach(var prop in fitted.Values)if(prop)prop.gameObject.SetActive(false);
        }else if(handKeys!=null)Wear("level2:3196",false);
        handKeys=null;
    }
    static string Nicename(Part p){
        switch(p.label){
            case "Tail_bunny":return "兔尾";
            case "Choke_bunny":return "兔装颈饰";
            case "Headband_bunny":return "兔耳";
            case "wristband_bunny":return "兔装腕带";
            case "Stockings_bunny":return "兔装长袜";
            case "Bunny Girl":return "兔装主体";
            case "Eyo_Underwear Top":return "内衣上件";
            case "Eyo_Underwear Bottom":return "内衣下件";
            default:return p.label;
        }
    }
    void TogglePart(Part p,ref string status){
        bool on=Active(p);
        if(GUILayout.Button((on?"卸下  ":"试穿  ")+Nicename(p),GUILayout.MinHeight(32))){
            if(switchItem!=null)Stop();
            Wear(p.code,!on);status=Nicename(p)+(on?"已卸下":"已穿上");
        }
        if(Active(p)){
            var colors=inventory.variants.Where(x=>x.code==p.code).ToArray();
            if(colors.Length>0){
                GUILayout.BeginHorizontal();
                foreach(var c in colors){
                    var text=c.name.Split('_').Last().Replace("White","白色").Replace("Black","黑色").Replace("Stripe","条纹");
                    if(chosenColors.TryGetValue(p.code,out var value)&&c.name==value)text="● "+text;
                    if(GUILayout.Button(text,GUILayout.MinHeight(29)))VariantFor(p.code,c.name);
                }
                GUILayout.EndHorizontal();
            }
        }
    }
    [Serializable] class Channel {public string name;public float[] values;}
    [Serializable] class FacePose {public string id;public Channel[] channels;public string[] omitted;}
    [Serializable] class Poses {public FacePose[] items;}
    SkinnedMeshRenderer face;
    Dictionary<string,FacePose> poses;
    FacePose pose;
    float[] saved;
    float poseTime;
    void SetupFace(){
        poses=JsonUtility.FromJson<Poses>(Resources.Load<TextAsset>(Prefix+"Face").text).items.ToDictionary(x=>x.id);
        face=Model.GetComponentsInChildren<SkinnedMeshRenderer>(true).FirstOrDefault(x=>x.sharedMesh && x.sharedMesh.GetBlendShapeIndex("eye_close")>=0 && x.sharedMesh.GetBlendShapeIndex("mouth_smile")>=0);
        if(face)saved=Enumerable.Range(0,face.sharedMesh.blendShapeCount).Select(face.GetBlendShapeWeight).ToArray();
    }
    void ResetFace(){
        if(face && saved!=null)for(int i=0;i<saved.Length;i++)face.SetBlendShapeWeight(i,saved[i]);
        pose=null;poseTime=0;
    }
    void ClearFace(){ResetFace();saved=null;face=null;poses=null;}
    void ApplyFace(){
        if(pose==null || !face)return;
        foreach(var c in pose.channels){
            int i=face.sharedMesh.GetBlendShapeIndex(c.name);
            if(i<0||c.values.Length==0)continue;
            float t=Mathf.Min(poseTime*30,c.values.Length-1);
            int f=(int)t;
            face.SetBlendShapeWeight(i,Mathf.Lerp(c.values[f],c.values[Mathf.Min(f+1,c.values.Length-1)],t-f));
        }
    }
    bool PlayLocal(ClipInfo info,AnimationClip clip){
        Stop();
        if(info.name=="Covering Breasts"){
            // Source binding path Armature/Hips/Spine/Chest/Shoulder_R/UpperArm_R, local Euler channel.
            var joint=Model.GetBoneTransform(HumanBodyBones.RightUpperArm);
            if(!joint)return false;
            joint.localRotation=Quaternion.Euler(-37.19200134f,11.734f,-33.11f);
            current=clip;return true;
        }
        if(info.name=="Vibrator"){
            if(info.zCurve==null||info.zCurve.Length!=4)return false;
            BeginSample(info);current=clip;allowRepeat=true;return true;
        }
        if(!face || !poses.TryGetValue(info.id,out pose))return false;
        current=clip;ApplyFace();return true;
    }
    static bool Has(string text,string term)=>string.IsNullOrEmpty(term)||text.IndexOf(term,StringComparison.OrdinalIgnoreCase)>=0;
    void Garments(ref Vector2 scroll,ref string status){
        int next=GUILayout.SelectionGrid(section,groups,4,GUILayout.Height(86));
        if(next!=section){section=next;scroll=Vector2.zero;}
        scroll=GUILayout.BeginScrollView(scroll);
        var group=groups[section];
        var list=Parts.Where(p=>Wearable(p)&&(group=="已穿"?Active(p):p.group==group)).GroupBy(x=>x.code).Select(x=>x.First()).ToArray();
        if(group=="已穿"&&GUILayout.Button("卸下所有试穿件",GUILayout.MinHeight(30))){
            Stop();foreach(var x in list)Wear(x.code,false);
        }
        if(group=="其他节点"||group=="泳装附加"||group=="兔装")GUILayout.Label("原角色附加节点 · 无独立商品关联");
        foreach(var p in list)TogglePart(p,ref status);
        GUILayout.EndScrollView();
    }
    void Props(ref Vector2 scroll,ref string status){
        scroll=GUILayout.BeginScrollView(scroll);
        if(GUILayout.Button("收起道具和陈列物",GUILayout.MinHeight(32))){
            Stop();ClearProp();
            foreach(var it in Parts.Where(x=>x.group=="道具"&&Wearable(x)))Wear(it.code,false);
        }
        foreach(var part in Parts.Where(x=>x.group=="道具")){
            if(Wearable(part))TogglePart(part,ref status);
            else if(GUILayout.Button("陈列  "+part.label,GUILayout.MinHeight(32))){Place(part.code,part.kind);status=part.label;}
        }
        GUILayout.Label("原始手持和掉落模型 · 仅在副本中展示");
        foreach(var item in Parts.Where(x=>x.kind=="drop"||x.kind=="hold").GroupBy(x=>x.code).OrderByDescending(x=>x.Any(p=>p.kind=="hold"))){
            GUILayout.BeginHorizontal();
            GUILayout.Label(item.First().label,GUILayout.Width(108));
            foreach(var kind in item.Select(x=>x.kind).Distinct()){
                bool selected=propCode==item.Key && propKind==kind;
                if(GUILayout.Button(selected?"收起":kind=="hold"?"手持":"地面",GUILayout.MinHeight(30))){
                    if(selected)ClearProp();else Place(item.Key,kind);
                }
            }
            GUILayout.EndHorizontal();
        }
        GUILayout.EndScrollView();
    }
    static string ActionTitle(ClipInfo clip){
        switch(clip.name){
            case "Chair Dildo Finish":return "座椅道具 · 结束";
            case "Chair Dildo Loop":return "座椅道具 · 循环";
            case "Chair Dildo Place-Take":return "座椅道具 · 放置与取回";
            case "Standing Masturbation Finisher":return "站立 · 结束";
            case "Standing Masturbtion":return "站立 · 动作";
            case "Lay Down Masturbate End":return "躺卧 · 结束";
            case "Lay Down Masturbate Start Both":return "躺卧 · 起止";
            case "Lay Down Masturbate":return "躺卧 · 动作";
            case "Vibrator":return "振动道具";
            case "ChairEdgeLoop":return "座椅边缘 · 循环";
            case "ChairRubFinishFrame":return "座椅摩擦 · 结束姿势";
            case "ChairRubFinished":return "座椅摩擦 · 结束";
            case "ChairRubSitDown":return "座椅摩擦 · 坐下";
            case "ClitRub":return "手部互动";
            case "ClitRubFinished":return "手部互动 · 结束";
            case "ClitRubFinishedFrame":return "手部互动 · 结束姿势";
            case "Dildo Finish":return "道具 · 结束";
            case "Dildo Loop":return "道具 · 循环";
            case "Dildo Sit":return "道具 · 坐下";
            case "MasturbateEnd":return "单人互动 · 结束";
            case "MasturbateEndFrame":return "单人互动 · 结束姿势";
            case "MasturbateLoop":return "单人互动 · 循环";
            case "NewDildoFinish":return "新版道具 · 结束";
            case "NewDildoLoop":return "新版道具 · 循环";
            case "NewDildoSit":return "新版道具 · 坐下";
            case "Orgasm Frame":return "高潮 · 姿势";
            case "Orgasm":return "高潮 · 动作";
            case "Chair Masturbation Fast":return "座椅互动 · 快速";
            case "Chair Masturbation Finish":return "座椅互动 · 结束";
            case "Chair Masturbation Start":return "座椅互动 · 开始";
            case "Chair Masturbation":return "座椅互动";
            case "Dildo Place":return "道具 · 放置";
            case "Dildo Take":return "道具 · 取回";
            case "Toy Masturbation Finish":return "道具互动 · 结束";
            case "Toy Masturbation Start":return "道具互动 · 开始";
            case "Toy Masturbation":return "道具互动";
            case "Wall Dildo Finish":return "墙面道具 · 结束";
            case "Wall Dildo":return "墙面道具 · 动作";
            case "WallDildoPlace":return "墙面道具 · 放置";
            case "WallDildoTake":return "墙面道具 · 取回";
            default:return clip.name;
        }
    }
    Rect searchRect;
    void MotionMenu(bool facial,ref Vector2 scroll,ref string status){
        if(!facial){
            int next=GUILayout.SelectionGrid(clipGroup,categoryLabels,3,GUILayout.Height(28*((categories.Length+2)/3)));
            if(next!=clipGroup){clipGroup=next;scroll=Vector2.zero;filter="";}
        }
        GUILayout.BeginHorizontal();GUILayout.Label("搜索",GUILayout.Width(45));
        GUI.SetNextControlName("MissionMotionSearch");
        string query=GUILayout.TextField(filter);
        if(Event.current.type==EventType.Repaint)searchRect=GUILayoutUtility.GetLastRect();
        if(GUI.GetNameOfFocusedControl()=="MissionMotionSearch" &&
           ((Event.current.rawType==EventType.MouseDown&&!searchRect.Contains(Event.current.mousePosition)) ||
            (Event.current.rawType==EventType.KeyDown&&(Event.current.keyCode==KeyCode.Escape||Event.current.keyCode==KeyCode.Return))))
            GUI.FocusControl(null);
        EditingSearch=GUI.GetNameOfFocusedControl()=="MissionMotionSearch";
        if(query!=filter){filter=query;scroll=Vector2.zero;}
        if(GUILayout.Button("清空",GUILayout.Width(54)))filter="";
        GUILayout.EndHorizontal();
        scroll=GUILayout.BeginScrollView(scroll);
        if(facial)GUILayout.Label("按同名形变映射 · 部分表情有差异");
        if(!facial && clipGroup==0){
            for(int i=0;i<extras.Length;i++)if(Has(extras[i]+titles[i],filter)&&GUILayout.Button(titles[i],GUILayout.MinHeight(32)))
                status=Play(extras[i])?titles[i]:"片段不可用";
        }else{
            foreach(var c in Extra){
                if(facial!=poses.ContainsKey(c.id) || (!facial&&c.category!=categories[clipGroup]))continue;
                if(!Has(ActionTitle(c)+" "+c.name+" "+c.id+" "+c.state,filter))continue;
                string caption=(c.handKeys!=null&&c.handKeys.Length>0?"同步 · ":"")+ActionTitle(c)+"   #"+c.id.Split(':').Last();
                if(c.name=="Vibrator")caption+="  ·  位移近似预览";
                if(GUILayout.Button(caption,GUILayout.MinHeight(32))){
                    bool ok=PlayExtra(c);
                    status=!ok?"副本缺少对应通道":c.name=="Vibrator"?"仅演示原位移曲线，原挂点未匹配":c.name;
                }
            }
        }
        GUILayout.EndScrollView();
    }
    void DrawCatalog(ref Vector2 scroll,ref string status){
        EditingSearch=false;
        GUILayout.Label("WASD 移动   Shift 跑   C 蹲下   Tab 隐藏");
        int p=GUILayout.Toolbar(page,sections,GUILayout.Height(32));
        if(p!=page){GUI.FocusControl(null);page=p;scroll=Vector2.zero;filter="";}
        if(current){
            float time=graph.IsValid()?(float)motion.GetTime():poseTime;
            GUILayout.Label(current.name+"   "+time.ToString("0.0")+" / "+current.length.ToString("0.0")+" s");
            GUILayout.BeginHorizontal();
            if(GUILayout.Button("停止并复位",GUILayout.Height(30)))Stop();
            DrawStateMode();
            if(!UsingStates && allowRepeat&&GUILayout.Button(repeat?"取消循环":"循环",GUILayout.Height(30)))repeat=!repeat;
            if(!HasMotionState && GUILayout.Button(speed==1?"慢放":"正常速度",GUILayout.Height(30)))speed=speed==1?.35f:1;
            GUILayout.EndHorizontal();
        }
        if(page==3 && HasMotionState){
            DrawMotionBar();
            if(DrawRoutes())return;
        }
        if(page==0)Garments(ref scroll,ref status);
        if(page==2)Props(ref scroll,ref status);
        if(page>=3)MotionMenu(page==4,ref scroll,ref status);
        if(page!=1)return;
        scroll=GUILayout.BeginScrollView(scroll);
        GUILayout.Label("按源片段事件切换 7 件配套衣物");
        foreach(var key in order){
            GUILayout.BeginHorizontal();
            GUILayout.Label(Items[key].partName,GUILayout.Width(90));
            foreach(bool wear in new[]{true,false})
                if(GUILayout.Button(wear?"穿上":"脱下",GUILayout.MinHeight(32)))status=Play(ClipName(key,wear),key,wear)?Items[key].partName+" · 穿脱预览":"缺少切换标记";
            GUILayout.EndHorizontal();
        }
        GUILayout.EndScrollView();
    }
}
