using UnityEngine;
using System;
using System.Linq;
using System.IO;
using System.Collections.Generic;
using Object=UnityEngine.Object;

// Plain Unity assets only. Never instantiate the donor player or run its components.
public sealed class SelekaPlayerSource {
    [Serializable] public class Row {public string category,label,name,key,source,kind,action,effect,jp,direct;public int id,price,rank,ring;public float x,y;}
    [Serializable] class Index {public Row[] items;}
    static readonly string[] roots={"IngameSelestia","OutgameSelestia","Dildo","DroppedCoat"};
    public SelekaControls Controls{get;private set;}
    static readonly string[] groups={"通用装备","袜类","鞋类","发型","身体彩绘","动作","动作轮盘","已选"};
    static readonly string[] tabs={"关卡部件","菜单部件","道具","动作","配置"};
    readonly GameObject[] assets=new GameObject[4];
    readonly List<Renderer>[] wear={new List<Renderer>(),new List<Renderer>()};
    readonly Dictionary<Renderer,GameObject> fitted=new Dictionary<Renderer,GameObject>();
    readonly List<AnimationClip> clips=new List<AnimationClip>();
    readonly Dictionary<string,Transform> bones=new Dictionary<string,Transform>();
    readonly HashSet<Transform> skeleton=new HashSet<Transform>();
    public readonly SelekaEquipment Equipment=new SelekaEquipment();
    public bool IsLive=>Equipment.Attached;
    bool preferLegacy;
    bool HasLegacy=>Parts(0)+Parts(1)+ClipCount>0;
    public bool AttachCurrent(Animator actor){
        if(Equipment.Items.Count==0 || (preferLegacy&&HasLegacy))return false;
        Equipment.Attach(actor);
        return true;
    }
    AssetBundle bundle;
    MissionsPreview stage;
    GameObject prop;
    int propId=-1,page,group;
    string query="",note="";
    string chosenPath;
    public Row[] Rows{get;private set;}
    public int Parts(int slot)=>wear[slot].Count;
    public int ClipCount=>clips.Count;
    public int Props=>assets.Skip(2).Count(x=>x);
    public string Note=>note;
    public static bool IsBundle(string path){
        if(!File.Exists(path))return false;
        using(var f=File.OpenRead(path)){
            foreach(var c in "UnityFS\0")if(f.ReadByte()!=c)return false;
        }
        return true;
    }
    public bool Load(string file=null){
        Close();
        var json=Resources.Load<TextAsset>("SelekaPlayerIndex");
        Rows=json?JsonUtility.FromJson<Index>(json.text).items:new Row[0];
        Controls=new SelekaControls(Rows);
        string path=file??chosenPath??Path.Combine(Application.streamingAssetsPath,"SelekaPlayer","models.bundle");
        note="";
        try{
            if(File.Exists(path)){
                if(IsBundle(path)){
                    bundle=AssetBundle.LoadFromFile(path);
                    if(bundle){
                        var paths=bundle.GetAllAssetNames();
                        for(int i=0;i<roots.Length;i++){
                            var match=paths.Where(p=>string.Equals(Path.GetFileNameWithoutExtension(p),roots[i],StringComparison.OrdinalIgnoreCase)).ToArray();
                            if(match.Length==1)assets[i]=bundle.LoadAsset<GameObject>(match[0]);
                        }
                        if(!assets[0]&&!assets[1]&&paths.Select(Path.GetFileName).Any(p=>p.Equals("Player.prefab",StringComparison.OrdinalIgnoreCase)||p.Equals("Manustia.prefab",StringComparison.OrdinalIgnoreCase))){
                            Array.Clear(assets,0,assets.Length);
                            note="跳过本体资源包";bundle.Unload(true);bundle=null;
                        }
                    }else note="Unity 无法载入所选包";
                }else note="该文件不能由 Unity 直接加载";
            }
            for(int i=0;i<roots.Length;i++){
                if(!assets[i])assets[i]=Resources.Load<GameObject>("SelekaPlayer/"+roots[i]);
            }
            for(int i=0;i<2;i++){
                var root=assets[i];
                if(!root)continue;
                foreach(var r in root.GetComponentsInChildren<Renderer>(true)){
                    if(!MeshOf(r))continue;
                    var n=r.name.ToLowerInvariant();
                    if(n=="body"||n=="body.001"||n=="selestia_body"||n=="face"||n=="head")continue;
                    wear[i].Add(r);
                }
                foreach(var animator in root.GetComponentsInChildren<Animator>(true)){
                    var controller=animator.runtimeAnimatorController;
                    if(!controller)continue;
                    foreach(var clip in controller.animationClips)
                        if(clip && !clips.Contains(clip))clips.Add(clip);
                }
            }
            if(assets[0]||assets[1])
                foreach(var c in Resources.LoadAll<AnimationClip>("SelekaPlayer/Motions"))
                    if(!clips.Contains(c))clips.Add(c);
            Equipment.Scan(Rows,assets,bundle);
            bool ready=HasLegacy || Equipment.Items.Count>0;
            if(!ready){
                if(note=="")note="未找到可读取的前作装备";
                page=4;
                if(bundle){bundle.Unload(true);bundle=null;}
            }else page=Parts(0)>0?0:Parts(1)>0?1:Props>0?2:3;
            return ready;
        }catch{Close();throw;}
    }
    static Mesh MeshOf(Renderer r){
        if(r is SkinnedMeshRenderer sm)return sm.sharedMesh;
        return r is MeshRenderer && r.TryGetComponent<MeshFilter>(out var f)?f.sharedMesh:null;
    }
    public void Attach(MissionsPreview preview){
        stage=preview;
        var model=preview.Model.transform;
        var body=SelestiaOutfit.Body(model);
        foreach(var t in body.bones)if(t)skeleton.Add(t);
        for(int i=0;i<(int)HumanBodyBones.LastBone;i++){
            var bone=preview.Model.GetBoneTransform((HumanBodyBones)i);
            if(bone)skeleton.Add(bone);
        }
        foreach(var g in skeleton.GroupBy(x=>x.name,StringComparer.Ordinal))
            if(g.Count()==1)bones[g.Key]=g.First();
    }
    static GameObject Visual(string label,Transform parent){
        var g=new GameObject(label){layer=30};
        g.transform.SetParent(parent,false);
        return g;
    }
    static void Discard(GameObject o){
        if(!o)return;
        o.SetActive(false);
        if(Application.isPlaying)Object.Destroy(o);else Object.DestroyImmediate(o);
    }
    static void MaterialCheck(Renderer r){
        if(r.sharedMaterials.Length==0 || r.sharedMaterials.Any(m=>!m||!m.shader||!m.shader.isSupported))
            throw new InvalidOperationException("材质或着色器不可用 "+r.name);
    }
    static string NodePath(Transform t,Transform root){
        var path=t.name;
        while(t.parent && t.parent!=root){t=t.parent;path=t.name+"/"+path;}
        return path;
    }
    public GameObject Toggle(int slot,int index){
        var r=wear[slot][index];
        if(fitted.TryGetValue(r,out var cached)){
            cached.SetActive(!cached.activeSelf);return cached;
        }
        MaterialCheck(r);
        var srcRoot=assets[slot].transform;
        GameObject go=null;
        try{
            if(r is SkinnedMeshRenderer sm){
                var src=sm.bones;
                if(src.Length==0||src.Length!=sm.sharedMesh.bindposes.Length)throw new InvalidOperationException("缺少原始绑定信息");
                var mapped=new Transform[src.Length];
                for(int i=0;i<src.Length;i++){
                    if(!src[i]||!src[i].IsChildOf(srcRoot)||!bones.TryGetValue(src[i].name,out mapped[i]))
                        throw new InvalidOperationException("未匹配骨骼 "+(src[i]?src[i].name:"#"+i));
                }
                go=Visual(r.name,stage.Model.transform);
                var dst=go.AddComponent<SkinnedMeshRenderer>();
                dst.bones=mapped;
                dst.rootBone=sm.rootBone && bones.TryGetValue(sm.rootBone.name,out var root)?root:stage.Model.transform;
                dst.sharedMesh=sm.sharedMesh;
                dst.sharedMaterials=sm.sharedMaterials;
                dst.updateWhenOffscreen=true;
                for(int j=0;j<sm.sharedMesh.blendShapeCount;j++)dst.SetBlendShapeWeight(j,sm.GetBlendShapeWeight(j));
            }else{
                var joint=r.transform.parent;
                while(joint && joint!=srcRoot&&!bones.ContainsKey(joint.name))joint=joint.parent;
                if(!joint||joint==srcRoot)throw new InvalidOperationException("没有可确认的挂点");
                go=Visual(r.name,bones[joint.name]);
                var m=joint.worldToLocalMatrix*r.transform.localToWorldMatrix;
                PlaceMesh(go,r,m);
            }
            fitted.Add(r,go);return go;
        }catch{Discard(go);throw;}
    }
    static void PlaceMesh(GameObject go,Renderer r,Matrix4x4 m){
        go.transform.localPosition=m.GetColumn(3);go.transform.localRotation=m.rotation;go.transform.localScale=m.lossyScale;
        go.AddComponent<MeshFilter>().sharedMesh=MeshOf(r);
        go.AddComponent<MeshRenderer>().sharedMaterials=r.sharedMaterials;
    }
    public GameObject Display(int id){
        Discard(prop);prop=null;
        if(propId==id){propId=-1;return null;}
        propId=-1;
        var root=assets[id];
        var holder=Visual(roots[id],stage.Model.transform.parent);
        try{
            foreach(var r in root.GetComponentsInChildren<Renderer>(true)){
                if(!MeshOf(r))continue;
                MaterialCheck(r);
                PlaceMesh(Visual(r.name,holder.transform),r,root.transform.worldToLocalMatrix*r.transform.localToWorldMatrix);
            }
            var all=holder.GetComponentsInChildren<Renderer>();
            if(all.Length==0)throw new InvalidOperationException("道具缺少可读网格");
            var b=all[0].bounds;
            foreach(var r in all)b.Encapsulate(r.bounds);
            var t=stage.Model.transform;
            var at=t.position+t.right*.52f+t.forward*.22f;
            at.y=.006f;
            holder.transform.position=at-new Vector3(b.center.x,b.min.y,b.center.z);
            propId=id;prop=holder;return holder;
        }catch{Discard(holder);throw;}
    }
    public bool Play(int index)=>stage!=null && stage.PlayHuman(clips[index]);
    public void Close(){
        Equipment.Clear();
        if(stage!=null && stage.Model)stage.Stop();
        foreach(var g in fitted.Values)Discard(g);
        Discard(prop);prop=null;propId=-1;
        fitted.Clear();bones.Clear();skeleton.Clear();stage=null;
        Array.Clear(assets,0,assets.Length);
        foreach(var w in wear)w.Clear();
        clips.Clear();Controls=null;query="";group=6;
        if(bundle)bundle.Unload(true);
        bundle=null;
    }
    bool Match(string text)=>string.IsNullOrEmpty(query)||text.IndexOf(query,StringComparison.OrdinalIgnoreCase)>=0;
    public bool Draw(ref Vector2 scroll,ref string status){
        GUILayout.Label("Seleka-san  ·  玩家");
        if(IsLive){
            Equipment.Draw(ref scroll,ref status);
        }else if(stage==null){
            GUILayout.Label(note);
            GUILayout.Label("以下仅为配置 · 尚无可穿戴的前作资源");
        }else{
            GUILayout.Label($"关卡 {Parts(0)}    菜单 {Parts(1)}    道具 {Props}    片段 {ClipCount}");
            int next=GUILayout.Toolbar(page,tabs,GUILayout.Height(32));
            if(next!=page){page=next;query="";scroll=Vector2.zero;}
            if(stage.IsPlaying && GUILayout.Button("停止并复位",GUILayout.Height(30)))stage.Stop();
        }
        bool refresh=false;
#if UNITY_EDITOR
        if(GUILayout.Button("打开前作单件或整包",GUILayout.MinHeight(32))){
            var path=UnityEditor.EditorUtility.OpenFilePanel("选择 Seleka-san 的 UnityFS 资源包","","");
            if(!string.IsNullOrEmpty(path)){
                if(IsBundle(path)){chosenPath=path;preferLegacy=false;refresh=true;}
                else status="所选文件不是可直接读取的 UnityFS 包";
            }
        }
#endif
        if(HasLegacy&&Equipment.Items.Count>0&&GUILayout.Button(IsLive?"查看独立预览":"返回当前角色装备",GUILayout.Height(30))){
            preferLegacy=IsLive;refresh=true;
        }
        if(IsLive)return refresh;
        if(page==4){
            int next=GUILayout.SelectionGrid(group,groups,4,GUILayout.Height(64));
            if(next!=group){group=next;scroll=Vector2.zero;query="";}
            if(stage!=null)GUILayout.Label("配置测试 · 与手动试穿独立");
        }
        if(page!=4||group<6){
            GUILayout.BeginHorizontal();GUILayout.Label("搜索",GUILayout.Width(48));
            var term=GUILayout.TextField(query);
            if(GUILayout.Button("清空",GUILayout.Width(56)))term="";
            if(term!=query){query=term;scroll=Vector2.zero;}
            GUILayout.EndHorizontal();
        }
        scroll=GUILayout.BeginScrollView(scroll);
        try{
            if(page==4){
                if(group==6)Controls.DrawWheel(ref status);
                else if(group==7)Controls.Summary();
                else{
                    if(group==5 && GUILayout.Button("外套顺序 · 查看下一步",GUILayout.MinHeight(30))){
                        int next=SelekaControls.NextCoat(Controls.Coat);
                        if(next==0)next=1;
                        var row=Rows.First(x=>x.category=="动作"&&x.id==next);
                        Controls.Choose(row);status="外套配置 · "+row.label;
                    }
                    foreach(var row in Rows)
                        if(row.category==groups[group]&&Match(row.label+" "+row.id+" "+row.key+" "+row.name+" "+row.jp+" "+row.action))
                            Controls.DrawEntry(row);
                }
            }else if(page<2){
                if(wear[page].Count==0)GUILayout.Label("没有可列出的穿戴网格");
                foreach(var r in wear[page]){
                    var path=NodePath(r.transform,assets[page].transform);
                    if(!Match(path))continue;
                    bool active=fitted.TryGetValue(r,out var item)&&item.activeSelf;
                    if(GUILayout.Button((active?"卸下  ":"试穿  ")+r.name,GUILayout.MinHeight(32))){
                        Toggle(page,wear[page].IndexOf(r));status=r.name;
                    }
                }
            }else if(page==2){
                string[] labels={"独立道具","落地外套"};
                for(int i=2;i<4;i++){
                    if(!assets[i]||!Match(labels[i-2]+roots[i]))continue;
                    if(GUILayout.Button((propId==i?"收起  ":"陈列  ")+labels[i-2],GUILayout.MinHeight(32)))Display(i);
                }
                if(Props==0)GUILayout.Label("未载入独立道具");
            }else{
                if(clips.Count==0)GUILayout.Label("没有可读取的控制器片段");
                for(int i=0;i<clips.Count;i++){
                    var clip=clips[i];
                    if(!Match(clip.name))continue;
                    if(!clip.humanMotion){GUILayout.Label("未映射  "+clip.name);continue;}
                    if(GUILayout.Button("播放  "+clip.name,GUILayout.MinHeight(32)))status=Play(i)?clip.name:"无法试播";
                }
            }
        }catch(InvalidOperationException error){status=error.Message;}
        GUILayout.EndScrollView();
        return refresh;
    }
}
