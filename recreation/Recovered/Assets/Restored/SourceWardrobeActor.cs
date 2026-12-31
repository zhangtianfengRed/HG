using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using UnityEngine;

// All transforms created here belong to the fitted actor. The Manaka preview is a read-only pose source.
public sealed partial class SourceWardrobe {
#pragma warning disable 0649
    [Serializable] class JointSpec { public string name,drive; public int parent; public float[] pos,rot,scale; }
    [Serializable] class MorphSpec { public string name; public long offset; }
    [Serializable] class RigPart { public string id; public int[] palette; public long offset; public int length; public string[] mats; public MorphSpec[] shapes; public float sole; }
    [Serializable] class HeelSpec { public string key; public float value,second; public string shape; public bool sock; }
    [Serializable] class RigSpec { public string title,hair; public JointSpec[] joints; public RigPart[] parts; public HeelSpec[] heels; public string[] starter; public float bareFloor; }
#pragma warning restore 0649
    class Link {
        public Transform joint,driver;
        public Quaternion sourceRest,driverRestInverse;
    }
    RigSpec native;
    Transform rigRoot;
    Transform[] rigBones;
    Link[] links;
    Transform pelvis;
    Vector3 pelvisRest,driverHip;
    int hipIndex;
    float ground,ratio;
    Dictionary<string,RigPart> nativeParts;
    Outfit baseLook,defaultHair;
    SkinnedMeshRenderer nativeSkin;
    [Serializable] class CastMember { public string id,title,skin,face,baseName; }
    [Serializable] class CastList { public CastMember[] actors; }
    bool IsCast=>source=="HypnoCast";
    CastMember[] cast;
    int castIndex,castPinned=-1;
    Transform castHead,focusLeftEye,focusRightEye;
    Vector3 portraitOffset;
    bool portrait;
    public bool CastPortrait=>IsCast && portrait && castHead!=null;
    public Vector3 CastFocus=>castHead.TransformPoint(portraitOffset);
    // Native actors are siblings of the hidden mannequin and may have different proportions.
    public bool TryNativeFocus(out Vector3 focus){
        focus=default;
        if(!rigRoot || !castHead)return false;
        focus=focusLeftEye && focusRightEye
            ? (focusLeftEye.position+focusRightEye.position)*.5f : CastFocus;
        return true;
    }
    string CastRig(){
        if(cast==null)cast=JsonUtility.FromJson<CastList>(File.ReadAllText(PathOf("cast.json"))).actors;
        if(cast==null || cast.Length==0)throw new InvalidDataException("催眠角色列表为空");
        return NativeFile(cast[castIndex].id+".json");
    }
    void BuildCast(){
        var selected=cast[castIndex];
        // Parts already contain the source prefab's visible clothes, hair and accessories.
        baseLook=Build(new Item{key="base",name=selected.title,parts=native.parts.Select(p=>p.id).ToArray(),slot="Base"});
        nativeSkin=(SkinnedMeshRenderer)baseLook.nodes[selected.skin];
        face=(SkinnedMeshRenderer)baseLook.nodes[selected.face];
        portraitOffset=castHead.InverseTransformPoint(rigRoot.TransformPoint(face.sharedMesh.bounds.center));
        hair=Array.Empty<Renderer>();
        baseLook.root.SetActive(true);
        Sweep();
        SyncActor();
    }
    void SelectCast(int index){
        if(index==castIndex)return;
        int previous=castIndex;
        CloseActor();
        try{
            castIndex=index;
            OpenActor();
        }catch{
            CloseActor();
            castIndex=previous;
            OpenActor();
            throw;
        }
    }
    void DrawCast(ref Vector2 scroll,ref string status){
        var active=cast[castIndex];
        int total=cast.Length;
        GUILayout.Label("HypnoWorker   /   "+(castIndex+1)+" / "+total);
        GUILayout.Label(active.title+"   "+active.id+"    原型  "+active.baseName);
        int next=castIndex;
        GUILayout.BeginHorizontal();
        if(Button("上一位"))next=(castIndex+total-1)%total;
        if(Button(portrait?"看全身":"看近景"))portrait=!portrait;
        if(Button("下一位"))next=(castIndex+1)%total;
        GUILayout.EndHorizontal();
        GUILayout.BeginHorizontal();
        if(Button(castPinned==castIndex?"取消标记":"标记当前"))castPinned=castPinned==castIndex?-1:castIndex;
        bool enabled=GUI.enabled;
        GUI.enabled=enabled && castPinned>=0 && castPinned!=castIndex;
        bool compare=Button(castPinned<0?"切换对比":"对比  "+cast[castPinned].title);
        GUI.enabled=enabled;
        GUILayout.EndHorizontal();
        if(compare && castPinned>=0)next=castPinned;
        scroll=GUILayout.BeginScrollView(scroll);
        for(int i=0;i<total;i++){
            if(i%3==0)GUILayout.BeginHorizontal();
            var bg=GUI.backgroundColor;
            if(i==castIndex)GUI.backgroundColor=new Color(.35f,.95f,.86f);
            if(GUILayout.Button((i==castPinned?"★ ":"")+(i+1).ToString("00")+"  "+cast[i].title+"\n"+cast[i].id,
                                GUILayout.Height(49),GUILayout.ExpandWidth(true)))next=i;
            GUI.backgroundColor=bg;
            if(i%3==2 || i==total-1)GUILayout.EndHorizontal();
        }
        GUILayout.EndScrollView();
        if(next!=castIndex){
            int previous=castIndex;
            status=Run(()=>SelectCast(next),cast[next].title+" · WASD 移动 · 右键旋转");
            if(compare && castIndex==next)castPinned=previous;
        }
    }
    bool preferNative=true;
    public bool ChangeActor {get;private set;}
    (string key,int color)[] pendingLook;
    static Vector3 Vector(float[] a)=>new Vector3(a[0],a[1],a[2]);
    string NativeFile(string name)=>Path.Combine(PathOf("Native"),name);
    void OpenActor(){
        ChangeActor=false;
        string rigFile=IsCast?CastRig():NativeFile("rig.json");
        if(IsCast || (preferNative && File.Exists(rigFile))){
            native=JsonUtility.FromJson<RigSpec>(File.ReadAllText(rigFile));
            nativeParts=native.parts.ToDictionary(x=>x.id);
            // Only the camera-isolated duplicate is hidden. Never disable any renderer on the real player.
            foreach(var r in stage.Model.GetComponentsInChildren<Renderer>(true)){
                r.enabled=false;r.forceRenderingOff=true;
            }
            var rig=GearActorRig.Spawn(source+"/"+(IsCast?cast[castIndex].id:"rig"),stage.Model.transform.parent);
            rigRoot=rig.transform;
            rigBones=rig.joints;
            if(rigBones.Length!=native.joints.Length)throw new InvalidDataException("原配预制体已过期 "+source);
            rigRoot.name=source+" · "+native.title;
            rigRoot.gameObject.SetActive(true);
            var mapped=new List<Link>();
            for(int i=0;i<rigBones.Length;i++){
                var j=native.joints[i];
                var b=rigBones[i];
                if(!b || b.name!=j.name)throw new InvalidDataException("原配预制体骨骼顺序已变化 "+i);
                if(j.drive=="Head")castHead=b;
                if(j.drive=="LeftEye")focusLeftEye=b;
                if(j.drive=="RightEye")focusRightEye=b;
                int index=Array.IndexOf(catalog.bones,j.drive);
                if(index<0 || !joints[index])continue;
                mapped.Add(new Link{joint=b,driver=joints[index],sourceRest=Quaternion.Inverse(rigRoot.rotation)*b.rotation,driverRestInverse=Quaternion.Inverse(bind[index].inverse.rotation)});
                if(j.drive=="Hips"){
                    hipIndex=index;pelvis=b;pelvisRest=b.localPosition;
                    driverHip=bind[index].inverse.MultiplyPoint3x4(Vector3.zero);
                }
            }
            if(!pelvis || mapped.Count<17)throw new InvalidDataException("主角骨架缺少映射");
            links=mapped.ToArray();
            float nativeHeight=rigRoot.InverseTransformPoint(pelvis.position).y-native.bareFloor;
            ratio=Mathf.Max(.1f,driverHip.magnitude)/Mathf.Max(.1f,nativeHeight);
            if(IsCast){BuildCast();return;}
            foreach(string id in new[]{"skin","face"}){
                var q=nativeParts[id];
                parts.Add(id,new Part{id=id,mats=q.mats,offset=q.offset,length=q.length});
            }
            baseLook=Build(new Item{key="base",name=native.title,parts=new[]{"skin","face"},slot="Base"});
            baseLook.root.SetActive(true);
            nativeSkin=(SkinnedMeshRenderer)baseLook.nodes["skin"];
            face=(SkinnedMeshRenderer)baseLook.nodes["face"];
            if(castHead)portraitOffset=castHead.InverseTransformPoint(rigRoot.TransformPoint(face.sharedMesh.bounds.center));
            defaultHair=Build(catalog.items.First(x=>x.key==native.hair));
            defaultHair.root.SetActive(true);hair=defaultHair.nodes.Values.ToArray();
        }
        var restore=pendingLook;pendingLook=null;
        if(restore!=null){
            foreach(var entry in restore){
                var it=catalog.items.First(i=>i.key==entry.key);
                Equip(it,false);
                if(entry.color!=0)Apply(worn[it.key],entry.color);
            }
        }else if(native!=null || playerOnly){
            var starter=native!=null?native.starter:JsonUtility.FromJson<RigSpec>(File.ReadAllText(NativeFile("rig.json"))).starter;
            foreach(var key in starter)Equip(catalog.items.First(x=>x.key==key));
        }
        Sweep();SyncActor();
    }
    void ActorPicker(){
        GUILayout.BeginHorizontal();
        GUILayout.Label(native!=null?source+" · "+native.title:source+" · 现有角色");
        if((native!=null || File.Exists(NativeFile("rig.json"))) && GUILayout.Button(native!=null?"切回现有角色":"使用原配角色",GUILayout.Width(142),GUILayout.Height(31))){
            FocusOff();pendingLook=worn.OrderBy(x=>x.Value.item.slot=="Set"?0:1).Select(x=>(x.Key,x.Value.color)).ToArray();
            preferNative=native==null;ChangeActor=true;
        }
        GUILayout.EndHorizontal();
    }
    void CloseActor(){
        baseLook?.Release();defaultHair?.Release();baseLook=defaultHair=null;
        if(rigRoot){rigRoot.gameObject.SetActive(false);Dispose(rigRoot.gameObject);}
        native=null;nativeSkin=null;nativeParts=null;rigRoot=null;rigBones=null;links=null;pelvis=null;
        castHead=focusLeftEye=focusRightEye=null;
        ChangeActor=false;hair=null;
    }
    public void SyncActor(){
        if(playerOnly){
            SyncFigure();
            if(local!=null){
                foreach(var owner in local.Sources)
                    foreach(var obj in owner.worn.Values)owner.RefreshBodyChannels(obj);
            }else foreach(var obj in worn.Values)RefreshBodyChannels(obj);
            return;
        }
        if(!rigRoot || !pelvis || stage==null || !stage.Model)return;
        var actor=stage.Model.transform;
        var scale=actor.lossyScale;
        rigRoot.localScale=scale*ratio;
        rigRoot.SetPositionAndRotation(actor.position-actor.up*(ground*ratio*scale.y),actor.rotation);
        var hipDelta=joints[hipIndex].position-body.transform.TransformPoint(driverHip);
        pelvis.localPosition=pelvisRest+pelvis.parent.InverseTransformVector(hipDelta);
        var invBody=Quaternion.Inverse(body.transform.rotation);
        foreach(var link in links){
            var delta=link.driver.rotation*link.driverRestInverse*invBody;
            link.joint.rotation=delta*rigRoot.rotation*link.sourceRest;
        }
    }
    void AdjustHeels(){
        if(native==null || !nativeSkin)return;
        ground=native.bareFloor;
        HeelSpec heel=null;
        foreach(var obj in worn.Values){
            foreach(var part in obj.nodes){
                if(!part.Value.enabled || !nativeParts.TryGetValue(part.Key,out var spec))continue;
                var match=native.heels.FirstOrDefault(x=>x.key==part.Key);
                if(match!=null && (heel==null || !match.sock)){
                    heel=match;ground=match.sock?Mathf.Min(spec.sole,native.bareFloor):spec.sole;
                }
            }
        }
        void ApplyHeel(SkinnedMeshRenderer sm){
            if(!sm || !sm.sharedMesh)return;
            for(int i=0;i<sm.sharedMesh.blendShapeCount;i++){
                var key=sm.sharedMesh.GetBlendShapeName(i).ToLowerInvariant().Replace("mesh","");
                if(!key.Contains("foot_heel"))continue;
                float value=0;
                if(heel!=null){
                    if(key.EndsWith(heel.shape.ToLowerInvariant(),StringComparison.Ordinal))value=heel.value;
                    else if(key.EndsWith("foot_heel2",StringComparison.Ordinal))value=heel.second;
                }
                sm.SetBlendShapeWeight(i,value);
            }
        }
        ApplyHeel(nativeSkin);
        foreach(var o in worn.Values)foreach(var r in o.nodes.Values)ApplyHeel(r as SkinnedMeshRenderer);
    }
}
