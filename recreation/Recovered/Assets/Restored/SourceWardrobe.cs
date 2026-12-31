using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEngine;
using Object=UnityEngine.Object;

// The files contain data only. No components or events from a donor project are executed.
public sealed partial class SourceWardrobe {
#pragma warning disable 0649
    [Serializable] class RoleShelf { public string title; public string[] keys; }
    [Serializable] class Catalog { public RoleShelf[] roles; public Item[] items; public Clip[] animations,local; public Part[] meshes; public string[] bones; }
    [Serializable] class Item {
        public string other; public string key,name,group,slot,gate,shop,idle; public string[] parts,actions; public bool floor; public Variant[] variants;
        // Already bound to the preview. The wardrobe only owns their visibility.
        [NonSerialized] public Renderer[] mounted;
    }
    [Serializable] class Variant { public string[] hide; public string name; public Change[] changes; }
    [Serializable] class Change { public string part,mat; public int index; }
    [Serializable] class Part { public string supplier,original,tint; public bool extraUV; public string id; public long offset; public int length; public string[] mats; }
    [Serializable] class FaceCurve { public string name; public float[] values; }
    [Serializable] class Clip { public bool faceOnly; public string facePath; public float begin,finish; public FaceCurve[] facial; public string id,name,group,path,file,face,gate,part; public long offset; public int frames,length; public bool manual,hidden; public string sync; public int[] show; public float[] samples; public bool preview; public float duration; public PropTrack[] tracks; }
    [Serializable] class PropTrack { public string part; public int axis; public float[] samples; }
    [Serializable] class Image { public string shared; public string id,name; public int width,height,format,mips,length,size; public long offset; public bool linear,cube; }
    [Serializable] class Surface {
        public string id,name,baseTex,bump,alpha,metal,emit;
        public float[] uv,color,emission;
        public float cut,metallic,gloss;
        public int maskMode,queue; public bool transparent;
    }
#pragma warning restore 0649
    static void Dispose(Object obj){
        if(!obj)return;
        if(Application.isPlaying)Object.Destroy(obj);else Object.DestroyImmediate(obj);
    }
    [Serializable] class StateLink { public string key,regular; public bool same; }
    [Serializable] class StateSamples { public string id; public float[] values; }
    [Serializable] class StateShape { public string part,label; public int n; public long offset; public float[] weights; public StateSamples[] clips; }
    [Serializable] class StateMap { public StateLink[] pairs; public StateShape[] controls; }
    class StateDriver { public SkinnedMeshRenderer skin; public int index; public StateShape shape; }
    StateMap states;
    readonly Dictionary<string,Item> stateBase=new Dictionary<string,Item>();
    void OpenStates(){
        if(!playerOnly || source!="Roxanne")return;
        states=JsonUtility.FromJson<StateMap>(File.ReadAllText(ReviewFile("states.json")));
        foreach(var pair in states.pairs){
            Item state=catalog.items.First(x=>x.key==pair.key),normal=catalog.items.First(x=>x.key==pair.regular);
            stateBase.Add(state.key,normal);
            // The controller animates the worn mesh. Leave the authored standalone mesh in the source tab.
            if(state.name=="Towel_Open" || state.name=="Jacket_Open"){
                state.parts=normal.parts;
                state.idle=state.name=="Towel_Open"?"Towel_Idle":"Jack_Idle";
            }
            if(pair.same){
                state.variants=normal.variants.Select(v=>new Variant{name=v.name,changes=v.changes.Select(
                    c=>new Change{part=state.parts[0],index=c.index,mat=c.mat}).ToArray()}).ToArray();
            }
        }
        foreach(var it in catalog.items){
            var bound=states.controls.Where(x=>it.parts.Contains(x.part)).SelectMany(x=>x.clips).Select(x=>x.id).Distinct().ToArray();
            if(bound.Length>0){
                if(it.name.StartsWith("Jacket_",StringComparison.Ordinal))
                    bound=bound.Where(id=>catalog.animations.Any(c=>c.id==id && c.name.StartsWith("Jack_",StringComparison.Ordinal))).ToArray();
                it.actions=bound;
            }
        }
    }
    void SampleState(Outfit obj,Clip motion,float time){
        if(obj.drivers.Count==0)return;
        bool bound=motion!=null && obj.drivers.Any(d=>d.shape.clips.Any(t=>t.id==motion.id));
        string key=bound?motion.id:obj.restClip;
        foreach(var d in obj.drivers){
            var track=d.shape.clips.FirstOrDefault(t=>t.id==key);
            float value=0;
            if(track!=null){
                var a=track.values;
                float f=Mathf.Clamp((bound?time:0)*60,0,a.Length-1);
                int i=(int)f;
                value=Mathf.Lerp(a[i],a[Math.Min(i+1,a.Length-1)],f-i);
            }
            d.skin.SetBlendShapeWeight(d.index,value);
        }
    }
    void SelectState(Item it){
        if(states==null){
            Equip(it);
            if(it.parts.Any(outerParts.Contains))hideOuter=false;
            detail=it.key;
            return;
        }
        var normal=stateBase.TryGetValue(it.key,out var regular)?regular:it;
        var previous=worn.Values.FirstOrDefault(o=>o.item==normal || (stateBase.TryGetValue(o.item.key,out var b) && b==normal));
        int color=previous==null?0:previous.color;
        if(previous!=null && playing!=null && previous.drivers.Any(d=>d.shape.clips.Any(t=>t.id==playing.id)))Stop();
        Equip(it);
        if(previous!=null && color>0 && it.variants!=null && color<=it.variants.Length && previous.item.variants[color-1].name==it.variants[color-1].name)
            Apply(worn[it.key],color);
        if(it.parts.Any(outerParts.Contains))hideOuter=false;
        detail=it.key;
        if(!string.IsNullOrEmpty(it.idle))Play(catalog.animations.First(c=>c.name==it.idle));
    }
    void StateButtons(Item it,ref string status){
        if(states==null)return;
        var normal=stateBase.TryGetValue(it.key,out var regular)?regular:it;
        if(regular!=null && Button("恢复常规穿法  "+regular.name))status=Run(()=>SelectState(regular),regular.name);
        foreach(var pair in states.pairs){
            if(pair.regular!=normal.key || pair.key==it.key)continue;
            var alt=catalog.items.First(x=>x.key==pair.key);
            if(Button("切换状态  "+alt.name))status=Run(()=>SelectState(alt),alt.name);
        }
    }
    class Outfit {
        public string restClip;
        public readonly HashSet<string> omitted=new HashSet<string>();
        public readonly List<StateDriver> drivers=new List<StateDriver>();
        public readonly List<Drape> fabric=new List<Drape>();
        public readonly List<ClothChannel> channels=new List<ClothChannel>();
        public Item item; public GameObject root; public int color=-1;
        public readonly Dictionary<string,Renderer> nodes=new Dictionary<string,Renderer>();
        public void Release(){
            if(item.mounted!=null){
                foreach(var r in item.mounted)if(r)r.forceRenderingOff=true;
                return;
            }
            if(root)root.SetActive(false);
            Dispose(root);
        }
    }
    readonly string source;
    public SourceWardrobe(string source,bool playerOnly=false){this.source=source;this.playerOnly=playerOnly;preferNative=!playerOnly;}
    public bool EditingSearch {get;private set;}
    string PathOf(string name)=>Path.Combine(Application.streamingAssetsPath,source,name);
    Catalog catalog;
    int roleIndex;
    bool pickingRole;
    string[] roleTitles;
    void OpenShop(){
        pickingRole=false;
        roleIndex=0;
        if(catalog.roles!=null && catalog.roles.Length>0)
            roleTitles=new[]{"全部"}.Concat(catalog.roles.Select(r=>r.title)).ToArray();
        if(!playerOnly || source!="HypnoWorker")return;
        var shop=JsonUtility.FromJson<Catalog>(File.ReadAllText(PathOf("Shop/catalog.json")));
        if(!catalog.bones.SequenceEqual(shop.bones))throw new InvalidDataException("角色衣柜骨骼版本不匹配");
        catalog.roles=shop.roles;
        roleTitles=new[]{"全部"}.Concat(shop.roles.Select(r=>r.title)).ToArray();
        catalog.items=catalog.items.Concat(shop.items).ToArray();
        catalog.meshes=catalog.meshes.Concat(shop.meshes).ToArray();
    }
    bool DrawRoles(ref Vector2 scroll){
        if(catalog.roles==null || catalog.roles.Length==0)return false;
        if(Button("角色衣柜 · "+roleTitles[roleIndex]+(pickingRole?"   收起":"   选择"))){
            pickingRole=!pickingRole;FocusOff();
        }
        if(!pickingRole)return false;
        for(int i=0;i<roleTitles.Length;i++){
            if(i%4==0)GUILayout.BeginHorizontal();
            if(Button(roleTitles[i])){
                roleIndex=i;pickingRole=false;search=detail="";group=0;scroll=Vector2.zero;
            }
            if(i%4==3 || i==roleTitles.Length-1)GUILayout.EndHorizontal();
        }
        return true;
    }
    MissionsPreview stage;
    SkinnedMeshRenderer body,face;
    Renderer[] hair;
    Transform[] joints;
    Matrix4x4[] bind;
    Shader shader;
    Dictionary<string,Part> parts;
    readonly Dictionary<string,Material> mats=new Dictionary<string,Material>();
    readonly Dictionary<string,AssetBundle> bundles=new Dictionary<string,AssetBundle>();
    readonly Dictionary<string,Outfit> worn=new Dictionary<string,Outfit>();
    string[] wardrobe,props,motions;
    static readonly string[] sections={"衣柜","道具","动作","已穿"};
    static readonly string[] propGroups={"特殊道具","随身道具","手持","装备道具","放置道具","效果","掉落物","道具"};
    int section,group;
    bool hideOuter;
    readonly HashSet<string> outerParts=new HashSet<string>();
    static bool OuterLayer(string slot)=>slot=="Shirt" || slot=="Skirt" || slot=="Outfit" || slot=="Coat" || slot=="Swimsuit";
    string search="",detail="";
    public void Open(MissionsPreview preview){
        if(local!=null)local.Open(preview);
        else OpenSource(preview);
    }
    // Select offline fits before either menu resolves its clip or blend partner.
    // IDs, source ranges, linked tracks and controller bindings stay unchanged.
    void UseArmFit(string file,params string[] ids){
        if(!File.Exists(PathOf(file))){
            Debug.LogWarning("本体适配缺少手臂修正包，沿用原动作 "+source+"/"+file);
            return;
        }
        foreach(var clip in catalog.animations)
            if(Array.IndexOf(ids,clip.id)>=0)clip.file=file;
    }
    void OpenSource(MissionsPreview preview){
        stage=preview;
        dynamicsReady=false;trackedHip=trackedChest=null;
        catalog=JsonUtility.FromJson<Catalog>(File.ReadAllText(PathOf("catalog.json")));
        if(local!=null && source=="HypnoWorker"){
            UseArmFit("Appearance/p14_motion","resources.assets:13787","resources.assets:13786",
                "resources.assets:13705","resources.assets:13857","resources.assets:13856");
            UseArmFit("arm_fit_0","resources.assets:13736","resources.assets:13737");
        }
        if(local!=null && source=="LoveRoom"){
            UseArmFit("arm_fit_0","sharedassets1.assets:1824","sharedassets1.assets:1764",
                "sharedassets1.assets:1811","sharedassets1.assets:1821","sharedassets1.assets:1830",
                "sharedassets1.assets:1842","sharedassets1.assets:1917","sharedassets1.assets:1860",
                "sharedassets1.assets:1865","sharedassets1.assets:1880","pose-101-action",
                "sharedassets1.assets:1797","sharedassets1.assets:1897","sharedassets1.assets:1853",
                "sharedassets1.assets:1854","sharedassets1.assets:1798","sharedassets1.assets:1807",
                "sharedassets1.assets:1818");
            UseArmFit("arm_fit_1","sharedassets1.assets:2270","pose-151-slowAction");
        }
        OpenShop();
        if(catalog.local!=null)catalog.animations=catalog.animations.Concat(catalog.local).ToArray();
        OpenStates();
        var actor=preview.Model.transform;
        body=SelestiaOutfit.Body(actor);
        if(!body)throw new InvalidDataException("找不到身体网格");
        var renderers=actor.GetComponentsInChildren<Renderer>(true);
        hair=preview.OriginalHair;
        face=renderers.OfType<SkinnedMeshRenderer>().FirstOrDefault(r=>r.sharedMesh && r.sharedMesh.GetBlendShapeIndex("eye_close")>=0);
        var bones=body.bones; var original=body.sharedMesh.bindposes;
        if(bones.Length!=original.Length)throw new InvalidDataException("预览骨骼与绑定矩阵不一致");
        var map=catalog.bones.Select(n=>Array.FindIndex(bones,x=>x && x.name==n)).ToArray();
        for(int i=0;i<map.Length;i++){
            if(map[i]<0 && i<bones.Length && bones.Length==map.Length && !bones[i])map[i]=i;
            if(map[i]<0)throw new InvalidDataException("缺少绑定 "+catalog.bones[i]);
        }
        joints=map.Select(i=>bones[i]).ToArray();bind=map.Select(i=>original[i]).ToArray();
        parts=catalog.meshes.ToDictionary(t=>t.id);
        shader=LookShader("lilToon");
        wardrobe=catalog.items.Select(x=>x.group).Distinct().Except(propGroups).ToArray();
        props=propGroups.Where(g=>catalog.items.Any(x=>x.group==g)).ToArray();
        motions=catalog.animations.Select(x=>x.group).Distinct().ToArray();
        outerParts.Clear();
        foreach(var item in catalog.items)if(OuterLayer(item.slot))outerParts.UnionWith(item.parts);
        if(pendingLook==null){group=section=0;search=detail="";hideOuter=false;}
        OpenFigure();
        OpenAppearance();
        if(local==null)OpenActor();
    }
    Material Mat(string id,Material template){
        if(mats.TryGetValue(id,out var found))return found;
        if(!template)template=Resources.Load<Material>("GearLooks/"+source+"/"+AssetKey(id));
        if(!template)throw new InvalidDataException("缺少预导入材质 "+source+"/"+id);
        // Per-preview copies keep shine and colour controls away from shared assets.
        var m=Object.Instantiate(template);
        m.name=template.name;
        if(m.GetTag("GearLabCloth",false)=="1" && m.HasProperty("_Smoothness")){
            float gloss=m.GetFloat("_Smoothness");
            clothGloss[id]=gloss;
            m.SetFloat("_Smoothness",gloss*shine);
        }
        mats.Add(id,m);
        return m;
    }
    void Sweep(){
        if(local!=null)local.Refresh();
        else SweepSource();
    }
    void SweepSource(){
        var active=new HashSet<Material>(worn.Values.SelectMany(x=>x.nodes.Values).SelectMany(x=>x.sharedMaterials));
        local?.KeepSharedMaterials(active);
        if(baseLook!=null)active.UnionWith(baseLook.nodes.Values.SelectMany(x=>x.sharedMaterials));
        if(defaultHair!=null)active.UnionWith(defaultHair.nodes.Values.SelectMany(x=>x.sharedMaterials));
        foreach(var id in mats.Keys.ToArray())if(!active.Contains(mats[id])){Dispose(mats[id]);mats.Remove(id);}
        if(local!=null)return;
        foreach(var kit in worn.Values.Where(x=>x.item.slot=="Set")){
            foreach(var node in kit.nodes){
                var piece=catalog.items.FirstOrDefault(x=>x.slot!="Set" && x.parts.Contains(node.Key));
                node.Value.enabled=piece==null || !worn.Values.Any(x=>x!=kit && (x.item.parts.Contains(node.Key) || Conflict(x.item,piece)));
            }
        }
        if(source=="LoveRoom"){
            // Hidden pieces remain equipped so switching colour restores them.
            var hidden=new HashSet<string>();
            foreach(var outfit in worn.Values){
                if(outfit.color==0)continue;
                var ids=outfit.item.variants[outfit.color-1].hide;
                if(ids!=null)hidden.UnionWith(ids);
            }
            foreach(var outfit in worn.Values)
                foreach(var pair in outfit.nodes)pair.Value.enabled=!hidden.Contains(pair.Key);
        }
        if(hair!=null){
            bool hasHair=worn.Values.Any(x=>x.item.slot=="Hair" ||
                (source=="NTRMaster" && x.item.slot=="Set" && catalog.items.Any(i=>i.slot=="Hair" && i.parts.Any(partId=>x.item.parts.Contains(partId)))));
            foreach(var h in hair)if(h)h.forceRenderingOff=hasHair;
        }
        foreach(var obj in worn.Values)foreach(var node in obj.nodes)
            if(outerParts.Contains(node.Key))node.Value.forceRenderingOff=hideOuter;
        AdjustHeels();
    }
    void Apply(Outfit obj,int color){
        var v=color==0?null:obj.item.variants[color-1];
        var swaps=new List<(Renderer node,Material[] values)>();
        foreach(var pair in obj.nodes){
            var ids=(string[])parts[pair.Key].mats.Clone();
            if(v!=null)foreach(var ch in v.changes)if(ch.part==pair.Key)ids[ch.index]=ch.mat;
            var supplier=Supplier(parts[pair.Key]);
            var defaults=obj.color<0 && color==0?pair.Value.sharedMaterials:null;
            var values=new Material[ids.Length];
            for(int i=0;i<ids.Length;i++)values[i]=supplier.Mat(ids[i],defaults==null?null:defaults[i]);
            swaps.Add((pair.Value,values));
        }
        foreach(var x in swaps){
            x.node.sharedMaterials=x.values;
            if(obj.item.floor || obj.item.slot=="Effect")continue;
            var role=obj.item.slot;
            if(role=="Base" && native!=null){
                if(x.node.name==(IsCast?cast[castIndex].face:"face"))role="Face";
                else if(x.node.name==(IsCast?cast[castIndex].skin:"skin"))role="Skin";
            }
            GearLabLook.SetSurface(x.node,x.values,role);
        }
        obj.color=color;
    }
    SourceWardrobe Supplier(Part part){
        if(string.IsNullOrEmpty(part.supplier) || part.supplier==source)return this;
        return local.Sources.First(s=>s.source==part.supplier);
    }
    static string AssetKey(string key)=>key.Replace(':','@').Replace('.','~');
    string PrefabPath(Item item){
        string mode=native!=null?"Native":playerOnly?"Local":"Preview";
        return "GearWear/"+source+"/"+mode+"/"+AssetKey(IsCast?cast[castIndex].id:item.key);
    }
    void BindChannels(Outfit obj,string id,SkinnedMeshRenderer skin,SourceWardrobe geometry,string key){
        var mesh=skin.sharedMesh;
        int turn=mesh.GetBlendShapeIndex("FabricTurn+"),trail=mesh.GetBlendShapeIndex("FabricTrail+");
        if(turn>=0 && trail>=0 && mesh.GetBlendShapeIndex("FabricTurn-")==turn+1 &&
           mesh.GetBlendShapeIndex("FabricTrail-")==trail+1){
            var slot=geometry.pieces.TryGetValue(key,out var piece)?piece.slot:obj.item.slot;
            float upper=slot=="Shirt" ? 1f : slot=="Coat" ? .65f : slot=="Outfit" ? .35f : 0f;
            obj.fabric.Add(new Drape{skin=skin,turn=turn,trail=trail,upper=upper});
        }
        if(playerOnly && geometry.followParts.Contains(key)){
            skin.quality=SkinQuality.Bone4;
            for(int j=0;j<shapeInputs.Length;j++){
                int plus=mesh.GetBlendShapeIndex("Fit+"+shapeInputs[j]);
                if(plus<0)continue;
                int input=body.sharedMesh.GetBlendShapeIndex(shapeInputs[j]);
                if(input<0)continue;
                obj.channels.Add(new ClothChannel{skin=skin,input=input,plus=plus,minus=plus+1,rest=geometry.panelRest[j]});
            }
        }
        if(states==null)return;
        foreach(var shape in states.controls){
            if(shape.part!=id)continue;
            int index=mesh.GetBlendShapeIndex("State/"+shape.label);
            if(index<0)throw new InvalidDataException("预制体缺少状态 "+id+"/"+shape.label);
            obj.drivers.Add(new StateDriver{skin=skin,index=index,shape=shape});
        }
    }
    // Instantiate the imported prefab before replacing any currently equipped items.
    Outfit Build(Item item){
        if(item.mounted!=null){
            var attached=new Outfit{item=item,color=0};
            for(int i=0;i<item.mounted.Length;i++)attached.nodes.Add(item.parts[i],item.mounted[i]);
            return attached;
        }
        if(hairFolder!=null)return BuildHair(item);
        string path=PrefabPath(item);
        var prefab=Resources.Load<GameObject>(path);
        if(!prefab || prefab.activeSelf || prefab.transform.childCount!=item.parts.Length)
            throw new InvalidDataException("服装预制体缺失或版本不匹配 "+path);
        var parent=item.floor?stage.Model.transform.parent:(native!=null?rigRoot:body.transform);
        var obj=new Outfit{item=item,root=Object.Instantiate(prefab,parent,false)};
        obj.root.name=item.name;
        var root=obj.root.transform;
        var floorBounds=new Bounds();
        try{
            for(int i=0;i<item.parts.Length;i++){
                var id=item.parts[i];
                var part=parts[id];
                var node=root.GetChild(i);
                if(node.name!=id)throw new InvalidDataException(path+" 子件顺序不一致 "+id);
                if(item.floor){
                    obj.nodes.Add(id,node.GetComponent<MeshRenderer>());
                    var tile=node.GetComponent<MeshFilter>().sharedMesh;
                    if(i==0)floorBounds=tile.bounds;
                    else floorBounds.Encapsulate(tile.bounds);
                    continue;
                }
                var skin=node.GetComponent<SkinnedMeshRenderer>();
                if(!skin || !skin.sharedMesh)throw new InvalidDataException(path+" 缺少网格 "+id);
                var nativePart=native!=null?nativeParts[id]:null;
                skin.bones=nativePart==null?joints:nativePart.palette.Select(x=>rigBones[x]).ToArray();
                skin.rootBone=nativePart==null?body.rootBone:rigRoot;
                var bounds=nativePart==null?body.localBounds:skin.sharedMesh.bounds;
                bounds.Expand(1f);skin.localBounds=bounds;
                bool borrowed=!string.IsNullOrEmpty(part.original);
                BindChannels(obj,id,skin,borrowed?Supplier(part):this,borrowed?part.original:id);
                if(item.slot=="Effect")skin.enabled=false;
                if(!string.IsNullOrEmpty(part.tint) && ColorUtility.TryParseHtmlString(part.tint,out var tint)){
                    var block=new MaterialPropertyBlock();
                    block.SetColor("_Color",tint);block.SetColor("_BaseColor",tint);
                    skin.SetPropertyBlock(block);
                }
                obj.nodes.Add(id,skin);
            }
            if(obj.root.TryGetComponent<GearHairMotion>(out var hairMotion))
                hairMotion.Bind(native!=null?castHead:stage.Model.GetBoneTransform(HumanBodyBones.Head));
            if(!string.IsNullOrEmpty(item.idle))obj.restClip=catalog.animations.First(c=>c.name==item.idle).id;
            SampleState(obj,null,0);
            Apply(obj,0);
            RefreshBodyChannels(obj);
            var figure=local?.Figure??this;
            if(figure.previewFigure)figure.FitFigure(obj);
            if(item.floor){
                var p=stage.Model.transform;
                root.position=p.position+p.right*.45f+p.forward*.22f-new Vector3(floorBounds.center.x,floorBounds.min.y-.005f,floorBounds.center.z);
            }
            return obj;
        }catch{obj.Release();throw;}
    }
    static bool Conflict(Item a,Item b){
        if(a.slot==b.slot)return a.slot!="Accessory";
        bool Full(string s)=>s=="Outfit" || s=="Swimsuit";
        bool Outer(string s)=>Full(s) || s=="Shirt" || s=="Skirt";
        return Full(a.slot)&&Outer(b.slot) || Full(b.slot)&&Outer(a.slot);
    }
    bool SamePiece(Item a,Item b){
        if(a==b || a.other==b.key || b.other==a.key)return true;
        foreach(string id in a.parts){
            if(b.parts.Contains(id))return true;
            if(source=="LoveRoom" && b.parts.Contains(id.EndsWith("_alt",StringComparison.Ordinal)
                ?id.Substring(0,id.Length-4):id+"_alt"))return true;
        }
        return false;
    }
    void Remove(string key){
        if(playing!=null && worn[key].drivers.Any(d=>d.shape.clips.Any(t=>t.id==playing.id)))Stop();
        if(playing!=null && !string.IsNullOrEmpty(playing.part) && worn[key].nodes.ContainsKey(playing.part))Stop();
        worn[key].Release();worn.Remove(key);
    }
    void Equip(Item item,bool startEffect=true){
        var obj=Build(item);
        if(local!=null)local.Replace(this,item);
        else{
            var members=item.slot=="Set"?catalog.items.Where(x=>x.slot!="Set" && x.parts.Any(p=>item.parts.Contains(p))).ToArray():Array.Empty<Item>();
            foreach(var s in worn.Values.Where(x=>Conflict(item,x.item) || (source=="LoveRoom" && SamePiece(item,x.item)) || members.Any(m=>m.key==x.item.key || Conflict(m,x.item))).ToArray())
                Remove(s.item.key);
        }
        worn.Add(item.key,obj);
        if(obj.root)obj.root.SetActive(true);
        if(local!=null)local.Refresh();
        if(startEffect && source=="NTRMaster" && item.key=="bat")BatState("Equip");
        if(startEffect && item.slot=="Effect" && item.actions.Length>0)Play(catalog.animations.First(c=>c.id==item.actions[0]));
    }
    // Match only channels shared by the source clip and the preview face.
    readonly Dictionary<int,float> savedFace=new Dictionary<int,float>();
    readonly Dictionary<int,float[]> activeFace=new Dictionary<int,float[]>();
    void BeginFace(Clip clip){
        if(!face)return;
        var curves=clip.facial;
        if(!string.IsNullOrEmpty(clip.facePath))
            curves=JsonUtility.FromJson<Clip>(File.ReadAllText(PathOf(clip.facePath))).facial;
        if(curves==null)return;
        foreach(var curve in curves){
            int index=face.sharedMesh.GetBlendShapeIndex(curve.name);
            if(index<0 || curve.values==null || curve.values.Length==0)continue;
            savedFace[index]=face.GetBlendShapeWeight(index);
            activeFace[index]=curve.values;
        }
    }
    void SampleFace(float time){
        if(!face || activeFace.Count==0)return;
        foreach(var pair in activeFace){
            var values=pair.Value;
            float frame=Mathf.Clamp(time*30f,0f,values.Length-1);
            int i=(int)frame;
            face.SetBlendShapeWeight(pair.Key,Mathf.Lerp(values[i],values[Math.Min(i+1,values.Length-1)],frame-i));
        }
    }
    Clip playing;
    int expression=-1;
    float original,trackTime,trackRate=1;
    bool trackPaused;
    void DrawTrackBar(){
        if(playing==null || string.IsNullOrEmpty(playing.part) || playing.manual)return;
        GUILayout.BeginHorizontal();
        if(Button(trackPaused?"继续":"暂停"))trackPaused=!trackPaused;
        if(Button("重播")){trackTime=0;trackPaused=false;UpdateLocal(0);}
        GUILayout.Label(trackRate.ToString("0.##")+"×",GUILayout.Width(48));
        trackRate=GUILayout.HorizontalSlider(trackRate,.25f,2f);
        if(Button("原速"))trackRate=1;
        GUILayout.EndHorizontal();
        GUILayout.Label(playing.name+" · "+(batAuto?"道具跟随":"局部轨道"));
    }
    bool loop=true;
    float manualWeight;
    void UpdateLocal(float time,bool reset=false){
        if(playing==null || string.IsNullOrEmpty(playing.part))return;
        void ApplyLocal(Clip clip){
            float progress=clip.manual?0:Mathf.Clamp01(time/clip.duration);
            float f=clip.manual?manualWeight:100f*(1+(clip.frames-1)*progress)/clip.frames;
            foreach(var obj in worn.Values){
                if(!obj.nodes.TryGetValue(clip.part,out var node) || !(node is SkinnedMeshRenderer skin))continue;
                int idx=skin.sharedMesh.GetBlendShapeIndex(clip.id);
                if(idx>=0)skin.SetBlendShapeWeight(idx,reset?0:f);
                if(clip.show!=null && clip.show.Length>0)
                    skin.enabled=!reset && clip.show[Mathf.RoundToInt(progress*(clip.show.Length-1))]!=0;
            }
        }
        if(string.IsNullOrEmpty(playing.sync))ApplyLocal(playing);
        else foreach(var q in catalog.local)if(q.sync==playing.sync)ApplyLocal(q);
    }
    void UpdateTracks(float time){
        if(playing==null || playing.tracks==null)return;
        foreach(var t in playing.tracks){
            foreach(var obj in worn.Values){
                if(!obj.nodes.TryGetValue(t.part,out var node) || !(node is SkinnedMeshRenderer skin))continue;
                float frame=Mathf.Max(0,time*60);
                int i=Mathf.Min((int)frame,t.samples.Length/3-1),j=Mathf.Min(i+1,t.samples.Length/3-1);
                for(int k=0;k<3;k++){
                    float delta=Mathf.Lerp(t.samples[i*3+k],t.samples[j*3+k],frame-i);
                    skin.SetBlendShapeWeight(t.axis+k,delta*10000f);
                }
            }
        }
    }
    // Clip durations include the original state speed. The user can still play each clip independently.
    bool batAuto,batAttack;
    void BatState(string state){
        var clip=catalog.local.First(c=>c.part=="n4798" && c.name=="HandBat_"+state);
        Play(clip);batAuto=true;
    }
    void FollowBat(bool moving){
        if(!batAuto || source!="NTRMaster" || playing==null || playing.part!="n4798")return;
        bool run=moving && (Input.GetKey(KeyCode.LeftShift) || Input.GetKey(KeyCode.RightShift));
        string desired=run?"Run":moving?"Walk":"Idle";
        float elapsed=trackTime/Mathf.Max(.001f,playing.duration);
        if(batAttack){
            batAttack=false;
            BatState(playing.name=="HandBat_Attack4"?"Attack6":"Attack4");
            return;
        }
        if(playing.name=="HandBat_Equip"){
            if(elapsed>=.7f)BatState("Idle");
            return;
        }
        if(playing.name=="HandBat_Attack4" && elapsed<.838f)return;
        if(playing.name=="HandBat_Attack6" && elapsed<(moving ? .829f : .87f))return;
        if(playing.name!="HandBat_"+desired)BatState(desired);
    }
    void DeviceControls(){
        if(source!="NTRMaster")return;
        if(worn.ContainsKey("bat")){
            GUILayout.BeginHorizontal();
            if(Button("球棒随移动"))BatState("Idle");
            if(Button("挥击 / 连击")){
                if(!batAuto)BatState("Idle");
                batAttack=true;
            }
            GUILayout.EndHorizontal();
        }
        if(worn.Values.Any(v=>v.nodes.ContainsKey("r19118"))){
            bool active=playing!=null && playing.part=="r19118";
            if(Button(active?"关闭道具":"启动道具")){
                if(active)Stop();else Play(catalog.local.First(c=>c.part=="r19118"));
            }
        }
    }
    void Stop(){
        batAuto=batAttack=false;
        if(face)foreach(var pair in savedFace)face.SetBlendShapeWeight(pair.Key,pair.Value);
        savedFace.Clear();activeFace.Clear();
        if(expression>=0 && face)face.SetBlendShapeWeight(expression,original);
        foreach(var o in worn.Values)SampleState(o,null,0);
        UpdateLocal(0,true);UpdateTracks(0);expression=-1;playing=null;
        if(stage!=null)stage.Stop();
    }
    AnimationClip LoadBlendPartner(string id){
        var other=catalog.animations.First(x=>x.id==id);
        // Both children of each verified HypnoWorker pair share one loaded bundle.
        return bundles[other.file].LoadAsset<AnimationClip>(other.path);
    }
    void PlayById(string id)=>Play(catalog.animations.First(c=>c.id==id && !c.hidden));
    bool HasGarmentEnd(Clip clip){
        if(states==null)return false;
        string idle=clip.name=="Towel_Open" || clip.name=="Towel_Close"?"Towel_Idle":
                    clip.name=="Jack_Open" || clip.name=="Jack_End"?"Jack_Idle":null;
        if(idle==null)return false;
        var open=catalog.items.First(x=>x.idle==idle);
        return worn.ContainsKey(open.key) || worn.ContainsKey(stateBase[open.key].key);
    }
    void Play(Clip clip){
        local?.StopOthers(this);
        Stop();
        if(clip.tracks!=null)foreach(var t in clip.tracks){
            var it=catalog.items.First(x=>x.parts.Contains(t.part));
            if(!worn.ContainsKey(it.key))Equip(it);
        }
        if(!string.IsNullOrEmpty(clip.part)){
            if(!worn.Values.Any(x=>x.item.parts.Contains(clip.part) && ((x.nodes[clip.part].enabled && (local==null || !x.nodes[clip.part].forceRenderingOff)) || x.item.slot=="Effect")))
                Equip(catalog.items.First(x=>x.slot!="Set" && x.parts.Contains(clip.part)),false);
            manualWeight=100;
        }else if(!string.IsNullOrEmpty(clip.face)){
            expression=face?face.sharedMesh.GetBlendShapeIndex(clip.face):-1;
            if(expression<0)throw new InvalidOperationException("缺少表情通道 "+clip.face);
            original=face.GetBlendShapeWeight(expression);
        }else if(!clip.faceOnly){
            StartHuman(clip,loop);
            stage.BindMotion(source,clip.id,PlayById,HasGarmentEnd(clip),LoadBlendPartner);
        }
        playing=clip;trackTime=0;trackPaused=false;UpdateLocal(0);
        BeginFace(clip);SampleFace(clip.begin);
        foreach(var o in worn.Values)SampleState(o,clip,0);
    }
    public void Follow(bool moving){
        if(local!=null){foreach(var owner in local.Sources)owner.FollowSource(moving);}
        else FollowSource(moving);
    }
    void FollowSource(bool moving){
        if(playing==null)return;
        if(!stage.HasMotionState && !trackPaused){
            trackTime+=Time.deltaTime*(string.IsNullOrEmpty(playing.part)?1:trackRate);
            FollowBat(moving);
        }
        if(!moving && HasGarmentEnd(playing) &&
           (stage.HasMotionState?stage.GarmentComplete:trackTime>=playing.duration)){
            bool towel=playing.name.StartsWith("Towel_",StringComparison.Ordinal);
            string idle=towel?"Towel_Idle":"Jack_Idle";
            var opened=catalog.items.First(x=>x.idle==idle);
            var closed=stateBase[opened.key];
            if(worn.ContainsKey(closed.key) || worn.ContainsKey(opened.key)){
                bool opening=playing.name.EndsWith("_Open",StringComparison.Ordinal);
                Stop();
                if(opening && worn.ContainsKey(opened.key))Play(catalog.animations.First(c=>c.name==idle));
                else if(opening || worn.ContainsKey(opened.key))SelectState(opening?opened:closed);
                return;
            }
        }
        if(string.IsNullOrEmpty(playing.part) && (moving || (expression<0 && !playing.faceOnly && !stage.IsPlaying))){Stop();return;}
        float d=Mathf.Max(.001f,playing.duration);
        float t=stage.HasMotionState?Mathf.Max(0,stage.SourceTime-playing.begin):
            (batAuto || loop)?trackTime%d:Mathf.Min(d,trackTime);
        if(expression>=0 && face){
            float f=t*30;var a=playing.samples;
            int i=Mathf.Min((int)f,a.Length-1);
            face.SetBlendShapeWeight(expression,Mathf.Lerp(a[i],a[Mathf.Min(i+1,a.Length-1)],f-i));
        }
        UpdateLocal(t);UpdateTracks(t);
        SampleFace(playing.finish>playing.begin?stage.SourceTime:t);
        foreach(var o in worn.Values)SampleState(o,playing,t);
    }
    public void Close(){
        if(local!=null)local.Close();
        else CloseSource();
    }
    void CloseSource(){
        Stop();
        trackRate=1;trackPaused=false;
        CloseFigure();
        CloseActor();
        foreach(var x in worn.Values)x.Release();
        worn.Clear();states=null;stateBase.Clear();SweepSource();CloseAppearance();
        foreach(var bundle in bundles.Values)if(bundle)bundle.Unload(true);
        bundles.Clear();catalog=null;parts=null;
        stage=null;face=body=null;hair=null;bind=null;joints=null;EditingSearch=false;
    }
    bool Match(string value)=>search.Length==0 || (value??"").IndexOf(search,StringComparison.OrdinalIgnoreCase)>=0;
    static bool Button(string text)=>GUILayout.Button(text,GUILayout.MinHeight(31));
    void FocusOff(){GUI.FocusControl(null);EditingSearch=false;}
    string Run(Action action,string message){
        FocusOff();
        try{action();return message;}
        catch(Exception e){Debug.LogException(e);return "未完成 · "+e.Message;}
        finally{Sweep();}
    }
    void DrawClip(Clip clip,ref string status){
        string label=(clip.preview?"[预览] ":"")+clip.name;
        if(!string.IsNullOrEmpty(clip.gate)){
            if(clip.gate.Length+label.Length>30)label+="\n"+clip.gate;
            else label+=" · "+clip.gate;
        }
        if(local!=null)label=source+"  ·  "+label;
        if(Button((playing==clip?"▶ ":"")+label)){
            local?.clearExpressions?.Invoke();
            status=Run(()=>Play(clip),clip.name);
        }
    }
    void DrawItem(Item it,ref string status){
        bool active=worn.ContainsKey(it.key);
        GUILayout.BeginVertical(GUI.skin.box);
        GUILayout.BeginHorizontal();
        bool clicked=local!=null?local.ItemButton(this,it,active):Button((active?"卸下  ":it.floor?"摆放  ":"试穿  ")+it.name);
        if(clicked){
            if(active){status=Run(()=>Remove(it.key),"卸下 "+it.name);detail="";}
            else{
                status=Run(()=>{
                    SelectState(it);
                },it.name);
                detail=it.key;
            }
        }
        if(GUILayout.Button(detail==it.key?"收起":"详情",GUILayout.Width(60),GUILayout.Height(31))){
            detail=detail==it.key?"":it.key;FocusOff();
        }
        GUILayout.EndHorizontal();
        if(detail==it.key){
            if(!string.IsNullOrEmpty(it.other)){
                var peer=catalog.items.First(i=>i.key==it.other);
                if(Button(it.key.EndsWith("-alt",StringComparison.Ordinal)?"恢复原款":"查看变化款"))
                    status=Run(()=>SelectState(peer),peer.name);
            }
            StateButtons(it,ref status);
            if(!string.IsNullOrEmpty(it.shop))GUILayout.Label(it.shop);
            if(!string.IsNullOrEmpty(it.gate))GUILayout.Label(it.gate);
            if(worn.TryGetValue(it.key,out var current) && it.variants!=null && it.variants.Length>0){
                var labels=new[]{"原款"}.Concat(it.variants.Select(v=>v.name)).ToArray();
                var next=GUILayout.SelectionGrid(current.color,labels,2,GUILayout.Height(30*((labels.Length+1)/2)));
                if(next!=current.color)status=Run(()=>Apply(current,next),labels[next]);
            }
            if(local!=null && it.slot=="Set" && current!=null)local.DrawPieces(this,current);
            // Alternate meshes usually have no curves. Use their sibling only for a requested bound action.
            var actionItem=it;
            if(stateBase.TryGetValue(it.key,out var sibling) && string.IsNullOrEmpty(it.idle)
               && states.controls.Any(d=>sibling.parts.Contains(d.part)))actionItem=sibling;
            if(actionItem.actions!=null && actionItem.actions.Length>0){
                GUILayout.Label(actionItem!=it?"相关动作 · 切回常规款播放":
                    states!=null && states.controls.Any(d=>actionItem.parts.Contains(d.part))?"相关动作 · 衣料联动":"相关动作 · 单独预览");
                foreach(var id in actionItem.actions){
                    var related=catalog.animations.First(c=>c.id==id);
                    if(states!=null && states.controls.Any(d=>actionItem.parts.Contains(d.part) && d.clips.Any(t=>t.id==id))){
                        if(Button(related.name))status=Run(()=>{
                            if(!worn.ContainsKey(actionItem.key))SelectState(actionItem);
                            Play(related);
                        },related.name);
                    }else DrawClip(related,ref status);
                }
            }
        }
        GUILayout.EndVertical();
    }
    public void Draw(ref Vector2 scroll,ref string status){
        if(catalog==null)return;
        if(local!=null){local.Draw(ref scroll,ref status);return;}
        if(IsCast){DrawCast(ref scroll,ref status);return;}
        if(!playerOnly)ActorPicker();
        HighlightControl();
        var page=GUILayout.Toolbar(section,HasFigure?figurePages:sections,GUILayout.Height(32));
        if(section!=page){section=page;group=0;search="";detail="";scroll=Vector2.zero;FocusOff();}
        if(HasFigure && section==4){EditingSearch=false;DrawFigure(ref scroll,ref status);return;}
        if(section==0 && DrawRoles(ref scroll))return;
        string[] groups=section==0?wardrobe:section==1?props:section==2?motions:Array.Empty<string>();
        if(groups.Length>0){
            int selection=GUILayout.SelectionGrid(group,groups,4,GUILayout.Height(30*((groups.Length+3)/4)));
            if(group!=selection){group=selection;search="";detail="";scroll=Vector2.zero;FocusOff();}
        }
        GUILayout.BeginHorizontal();
        GUILayout.Label("搜索",GUILayout.Width(42));
        GUI.SetNextControlName("SourceGearSearch");
        string next=GUILayout.TextField(search,60,GUILayout.Height(28));
        if(next!=search){scroll=Vector2.zero;search=next;}
        EditingSearch=GUI.GetNameOfFocusedControl()=="SourceGearSearch";
        if(GUILayout.Button("清空",GUILayout.Width(63),GUILayout.Height(28))){search="";FocusOff();scroll=Vector2.zero;}
        GUILayout.EndHorizontal();
        GUILayout.BeginHorizontal();
        if(Button("停止动作"))status=Run(Stop,"WASD 移动 · Shift 跑 · C 蹲");
        stage.DrawStateMode();
        bool repeat=stage.UsingStates?loop:GUILayout.Toggle(loop,"循环",GUILayout.Width(66),GUILayout.Height(30));
        if(repeat!=loop){loop=repeat;if(playing!=null && !playing.faceOnly && expression<0 && string.IsNullOrEmpty(playing.part))stage.SetSourceLoop(loop);}
        if(Button(hideOuter?"显示外衣":"隐藏外衣"))status=Run(()=>hideOuter=!hideOuter,hideOuter?"已显示外衣":"外衣已隐藏 · 保留装备");
        if(Button("卸下全部"))status=Run(()=>{Stop();hideOuter=false;foreach(var k in worn.Keys.ToArray())Remove(k);},"已卸下");
        GUILayout.EndHorizontal();
        DeviceControls();
        if(playing!=null && playing.manual){
            GUILayout.Label(playing.name+"    "+Mathf.RoundToInt(manualWeight)+"%");
            manualWeight=GUILayout.HorizontalSlider(manualWeight,0,100);
            UpdateLocal(0);
        }
        if(section==2){
            DrawTrackBar();stage.DrawMotionBar();
            if(stage.DrawRoutes())return;
        }
        scroll=GUILayout.BeginScrollView(scroll);
        if(section==2){
            foreach(var clip in catalog.animations){
                if(clip.hidden)continue;
                if(search.Length==0?clip.group==groups[group]:Match(clip.name+" "+clip.group+" "+clip.gate))DrawClip(clip,ref status);
            }
        }else{
            foreach(var it in catalog.items){
                if(section==0 && roleIndex>0 && !catalog.roles[roleIndex-1].keys.Contains(it.key))continue;
                if(section==3){if(!worn.ContainsKey(it.key))continue;}
                else if(search.Length==0){if(groups.Length==0 || groups[group]!=it.group)continue;}
                else if(!groups.Contains(it.group))continue;
                if(Match(it.name+" "+it.group+" "+it.shop+" "+it.gate))DrawItem(it,ref status);
            }
        }
        GUILayout.EndScrollView();
    }
}
