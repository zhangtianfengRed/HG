using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using UnityEngine;
using Row=SelekaPlayerSource.Row;
using Object=UnityEngine.Object;

// Read renderer data only. The target's hierarchy, transforms, meshes and avatar are read-only.
public sealed class SelekaEquipment {
    public sealed class Part {
        public Row row;
        public string label,source,group;
        public GameObject prefab;
        public Material stocking;
        public Renderer single;
        public bool display;
        internal GameObject current;
        public bool Active=>current!=null && current.activeSelf;
    }
    sealed class Link {
        public Transform joint;
        public GameObject item;
        public Matrix4x4 local;
        public SkinnedMeshRenderer skin,body;
        public int[] morphs;
        public void Follow(){
            if(!item)return;
            if(skin&&body){
                for(int i=0;i<morphs.Length;i++)if(morphs[i]>=0)
                    skin.SetBlendShapeWeight(i,body.GetBlendShapeWeight(morphs[i]));
                return;
            }
            if(!joint)return;
            var m=joint.localToWorldMatrix*local;
            item.transform.SetPositionAndRotation(m.GetColumn(3),m.rotation);
            item.transform.localScale=m.lossyScale;
        }
    }
    readonly List<Link> links=new List<Link>();
    public readonly List<Part> Items=new List<Part>();
    readonly Dictionary<string,Transform> rig=new Dictionary<string,Transform>();
    readonly Dictionary<string,Row> aliases=new Dictionary<string,Row>(StringComparer.OrdinalIgnoreCase);
    readonly Dictionary<Row,Part> known=new Dictionary<Row,Part>();
    static readonly string[] Groups={"内衣","随身道具","服装配饰","鞋袜","放置道具","已穿戴"};
    public bool Attached=>body!=null;
    SkinnedMeshRenderer body;
    Transform actor;
    int filter;
    static string Group(Row row){
        if(row.category=="鞋类"||row.category=="袜类")return Groups[3];
        switch(row.id){
            case 0:case 1:case 5:case 6:case 16:case 20:case 33:return Groups[0];
            case 2:case 3:case 4:case 7:case 9:case 10:case 11:case 15:case 17:case 32:return Groups[1];
            default:return Groups[2];
        }
    }
    static string Label(Row row){
        if(row.category=="通用装备"){
            switch(row.id){
                case 5:return "振动内裤 1";
                case 6:return "振动内裤 2";
                case 17:return "振动道具";
                case 32:return "固定式振动器";
                case 16:return "吊袜带";
                case 0:return "遮贴";
                case 1:return "胸贴";
            }
        }
        return row.label;
    }
    static T Field<T>(Component c,string key) where T:class{
        var type=c.GetType();
        const BindingFlags mask=BindingFlags.Instance|BindingFlags.NonPublic|BindingFlags.Public;
        var f=type.GetField("<"+key+">k__BackingField",mask)??type.GetField(key,mask);
        return f?.GetValue(c) as T;
    }
    void Add(Row row,GameObject go,string source,Renderer single=null,Material material=null){
        if(!go||row==null||known.ContainsKey(row))return;
        if(!single && !go.GetComponentsInChildren<Renderer>(true).Any(r=>r is MeshRenderer || r is SkinnedMeshRenderer))return;
        var part=new Part{row=row,label=Label(row),group=Group(row),prefab=go,source=source,single=single,stocking=material};
        known.Add(row,part);Items.Add(part);
    }
    void ReadFields(GameObject prefab,Row[] rows){
        if(!prefab)return;
        const string ns="HadakaCoat.Objects3D.Sellestia.Scripts.";
        foreach(var c in prefab.GetComponentsInChildren<MonoBehaviour>(true)){
            if(!c)continue;
            var cls=c.GetType().FullName;
            if(cls==ns+"PlayerController"||cls=="HadakaCoat.ObjectsUi.OutGame.OutGameMenuScene.OutGameCharacterController"){
                var coat=Field<GameObject>(c,"coatObject");
                if(coat&&coat!=prefab)Add(aliases["coatObject"],coat,prefab.name+"/coatObject");
            }
            if(cls==ns+"PlayerAccessoryController"||cls==ns+"PlayerShoesController"){
                bool shoes=cls==ns+"PlayerShoesController";
                string key=shoes?"shoesObjects":"Accessory";
                var arr=Field<GameObject[]>(c,key);
                if(arr==null)continue;
                foreach(var row in rows.Where(r=>r.category==(shoes?"鞋类":"通用装备"))){
                    int index=shoes?(row.id==38?1:row.id==39?0:-1):row.id;
                    if(index>=0&&index<arr.Length&&arr[index]&&arr[index]!=prefab)
                        Add(row,arr[index],prefab.name+"/"+key+"["+index+"]");
                }
            }
            if(cls==ns+"PlayerStockingController"){
                var sm=Field<SkinnedMeshRenderer>(c,"stokingMesh");
                var mats=Field<Material[]>(c,"stokingMaterials");
                if(!sm || mats==null)continue;
                foreach(var row in rows.Where(r=>r.category=="袜类" && r.id>100)){
                    int i=row.id-101;
                    if(i<mats.Length&&mats[i])Add(row,sm.gameObject,prefab.name+"/stokingMaterials["+i+"]",sm,mats[i]);
                }
            }
        }
    }
    public void Scan(Row[] rows,GameObject[] roots,AssetBundle bundle){
        Clear();
        foreach(var r in rows){
            if(r.category=="通用装备")aliases.Add("Accessory_"+r.id,r);
            else if(r.category=="袜类"&&r.id>100)aliases.Add("Stocking_"+r.id,r);
            else if(r.category=="鞋类"&&(r.id==38||r.id==39))aliases.Add("Shoes_"+r.id,r);
            else continue;
            if(!string.IsNullOrEmpty(r.key))aliases.Add(r.key,r);
        }
        // coatObject is a field, separate from the DroppedCoat display and from shop IDs.
        aliases.Add("coatObject",new Row{category="外套",label="外套",id=-1});
        ReadFields(roots[0],rows);
        ReadFields(roots[1],rows);
        // Exported prefabs can retain named groups even when the donor scripts are absent.
        foreach(var prefab in roots.Take(2)){
            if(!prefab)continue;
            var nodes=prefab.GetComponentsInChildren<Transform>(true)
                .Where(t=>t!=prefab.transform&&aliases.ContainsKey(t.name)).GroupBy(t=>aliases[t.name]);
            foreach(var g in nodes){
                if(g.Count()!=1)continue;
                var t=g.First();
                Add(g.Key,t.gameObject,prefab.name+"/"+t.name);
            }
        }
        foreach(var go in Resources.LoadAll<GameObject>("SelekaPlayer/Items"))
            if(aliases.TryGetValue(go.name,out var row))Add(row,go,"Items/"+go.name);
        if(bundle){
            foreach(var file in bundle.GetAllAssetNames()){
                if(!aliases.TryGetValue(Path.GetFileNameWithoutExtension(file),out var row))continue;
                Add(row,bundle.LoadAsset<GameObject>(file),file);
            }
        }
        for(int i=2;i<4;i++)if(roots[i]){
            Items.Add(new Part{label=i==2?"独立道具":"落地外套",prefab=roots[i],source=roots[i].name,group=Groups[4],display=true});
        }
        filter=Array.FindIndex(Groups,g=>Items.Any(x=>x.group==g));
        if(filter<0)filter=0;
    }
    public void Attach(Animator avatar){
        if(!avatar||!avatar.isHuman)throw new InvalidOperationException("当前角色缺少人体骨架");
        actor=avatar.transform;body=SelestiaOutfit.Body(actor);
        var bones=new HashSet<Transform>(body.bones.Where(b=>b&&b.IsChildOf(actor)));
        for(int i=0;i<(int)HumanBodyBones.LastBone;i++){
            var bone=avatar.GetBoneTransform((HumanBodyBones)i);
            if(bone&&bone.IsChildOf(actor))bones.Add(bone);
        }
        rig.Clear();
        foreach(var list in bones.GroupBy(t=>t.name))if(list.Count()==1)rig.Add(list.Key,list.First());
    }
    static void Release(GameObject go){
        if(!go)return;
        go.SetActive(false);
        if(Application.isPlaying)Object.Destroy(go);else Object.DestroyImmediate(go);
    }
    static void Require(bool ok,string error){if(!ok)throw new InvalidOperationException(error);}
    static bool BodyName(string n){
        switch(n.ToLowerInvariant()){
            case "body":case "body.001":case "selestia_body":case "head":case "face":case "ingameselestia":case "outgameselestia":return true;
            default:return false;
        }
    }
    void CopyPart(Part part,Renderer src,GameObject holder,List<Link> pending){
        Require(!BodyName(src.name),"跳过人物本体 "+src.name);
        var sm=src as SkinnedMeshRenderer;
        var converted=src.GetComponent<SelestiaOutfit>();
        Mesh mesh=sm?sm.sharedMesh:src.GetComponent<MeshFilter>()?.sharedMesh;
        if(!mesh && converted)mesh=converted.garmentMesh;
        Require(mesh && mesh!=body.sharedMesh&&!BodyName(mesh.name),"缺少独立装备网格 "+src.name);
        var materials=src.sharedMaterials;
        if(part.stocking&&materials.Length>0)materials[0]=part.stocking;
        Require(materials.Length>=mesh.subMeshCount&&materials.All(m=>m&&m.shader&&m.shader.isSupported&&m.shader.name!="Hidden/InternalErrorShader"),"材质缺失或不可用 "+src.name);
        var go=new GameObject(src.name){layer=body.gameObject.layer,hideFlags=HideFlags.DontSave};
        go.transform.SetParent(holder.transform,false);
        if(sm&&!part.display){
            string[] names=sm.bones.Select(x=>x?x.name:"").ToArray();
            if(names.Length==0&&converted&&converted.bones!=null)names=converted.bones;
            Require(names.Length>0&&names.Length==mesh.bindposeCount,"骨骼与绑定姿势数量不符 "+src.name);
            var mapped=new Transform[names.Length];
            for(int i=0;i<names.Length;i++)
                Require(!String.IsNullOrEmpty(names[i])&&rig.TryGetValue(names[i],out mapped[i]),"当前骨架未匹配 "+names[i]);
            var dst=go.AddComponent<SkinnedMeshRenderer>();
            dst.bones=mapped;
            dst.rootBone=sm.rootBone&&rig.TryGetValue(sm.rootBone.name,out var root)?root:body.rootBone;
            dst.sharedMesh=mesh;dst.sharedMaterials=materials;
            dst.localBounds=body.localBounds;dst.updateWhenOffscreen=true;
            var morphs=new int[mesh.blendShapeCount];
            for(int i=0;i<mesh.blendShapeCount;i++){
                int j=body.sharedMesh.GetBlendShapeIndex(mesh.GetBlendShapeName(i));
                morphs[i]=j;
                if(j>=0)dst.SetBlendShapeWeight(i,body.GetBlendShapeWeight(j));
                else if(sm.sharedMesh)dst.SetBlendShapeWeight(i,sm.GetBlendShapeWeight(i));
            }
            if(morphs.Any(i=>i>=0))pending.Add(new Link{item=go,skin=dst,body=body,morphs=morphs});
            return;
        }
        go.AddComponent<MeshFilter>().sharedMesh=mesh;
        go.AddComponent<MeshRenderer>().sharedMaterials=materials;
        if(part.display){
            var m=part.prefab.transform.worldToLocalMatrix*src.transform.localToWorldMatrix;
            go.transform.localPosition=m.GetColumn(3);go.transform.localRotation=m.rotation;go.transform.localScale=m.lossyScale;
        }else{
            var anchor=src.transform;
            while(anchor&&!rig.ContainsKey(anchor.name))anchor=anchor.parent;
            Require(anchor,"没有原始道具挂点 "+src.name);
            // Keep the cloned visual outside the character hierarchy, including for rigid props.
            var local=anchor.worldToLocalMatrix*src.transform.localToWorldMatrix;
            pending.Add(new Link{joint=rig[anchor.name],item=go,local=local});
        }
    }
    void Remove(Part p){
        if(!p.current)return;
        links.RemoveAll(x=>!x.item||x.item.transform.IsChildOf(p.current.transform));
        Release(p.current);p.current=null;
    }
    public GameObject Toggle(Part part){
        Require(Attached&&Items.Contains(part),"装备未连接到当前角色");
        if(part.Active){Remove(part);return null;}
        var holder=new GameObject("Seleka · "+part.source){hideFlags=HideFlags.DontSave,layer=body.gameObject.layer};
        var pending=new List<Link>();
        holder.SetActive(false);
        try{
            var pieces=part.single?new[]{part.single}:part.prefab.GetComponentsInChildren<Renderer>(true)
                .Where(r=>r is SkinnedMeshRenderer||r is MeshRenderer).ToArray();
            Require(pieces.Length>0,"缺少渲染部件");
            foreach(var r in pieces)CopyPart(part,r,holder,pending);
            foreach(var follow in pending)follow.Follow();
            holder.SetActive(true);
            if(part.display){
                var renders=holder.GetComponentsInChildren<Renderer>();
                var b=renders[0].bounds;
                foreach(var r in renders)b.Encapsulate(r.bounds);
                var at=actor.position+actor.right*.52f+actor.forward*.22f;at.y=.006f;
                holder.transform.position=at-new Vector3(b.center.x,b.min.y,b.center.z);
            }
            // Change an occupied slot only once every renderer of the new item has bound.
            foreach(var other in Items.Where(x=>x.Active)){
                if(part.display && other.display || !part.display && !other.display &&
                  (part.row.category=="鞋类"||part.row.category=="袜类") && part.row.category==other.row.category)Remove(other);
            }
            part.current=holder;links.AddRange(pending);
            return holder;
        }catch{Release(holder);throw;}
    }
    public void Follow(){
        if(!Attached)return;
        foreach(var link in links)link.Follow();
    }
    public void RemoveAll(){foreach(var p in Items)Remove(p);}
    public void Clear(){
        RemoveAll();links.Clear();Items.Clear();aliases.Clear();known.Clear();rig.Clear();actor=null;body=null;
    }
    public void Draw(ref Vector2 scroll,ref string status){
        GUILayout.Label("当前角色 · "+Items.Count+" 件可读装备与道具");
        int next=GUILayout.SelectionGrid(filter,Groups,3,GUILayout.Height(62));
        if(next!=filter){filter=next;scroll=Vector2.zero;}
        if(GUILayout.Button("卸下全部前作装备",GUILayout.Height(30)))RemoveAll();
        scroll=GUILayout.BeginScrollView(scroll);
        var listed=Items.Where(x=>filter==5?x.Active:x.group==Groups[filter]).ToArray();
        if(listed.Length==0)GUILayout.Label(filter==5?"暂无已穿戴部件":"本分类没有读取到独立部件");
        foreach(var part in listed){
            string title=part.label+(part.row!=null&&part.row.id>=0?"  #"+part.row.id:"");
            if(GUILayout.Button((part.Active?part.display?"收起  ":"卸下  ":part.display?"放置  ":"穿上  ")+title,GUILayout.MinHeight(34))){
                try{Toggle(part);status=title+" · "+(part.Active?"已加载":"已卸下");}
                catch(InvalidOperationException ex){status=ex.Message;}
            }
        }
        GUILayout.EndScrollView();
    }
}

