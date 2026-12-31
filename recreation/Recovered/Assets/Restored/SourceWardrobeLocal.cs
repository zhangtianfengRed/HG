using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

public sealed partial class SourceWardrobe {
    LocalCloset local;
    public bool RepeatActions=>loop;
    public void BindMissionActions(GearActionMenu.Entry[] entries,Action<GearActionMenu.Entry> perform){
        local.missionActions=entries.Where(e=>e.group==4 && e.source=="Missions" && !e.expression).ToArray();
        local.perform=perform;
    }
    public void BindFaceControls(GearActionMenu.Entry[] entries,Func<GearActionMenu.Entry> selected,Action clear){
        local.faceEntries=entries.Where(e=>e.expression).ToArray();
        local.selectedExpression=selected;
        local.clearExpressions=clear;
    }
    readonly Dictionary<string,Item> pieces=new Dictionary<string,Item>();

    // One preview and one figure controller. Mesh, material, animation and item IDs
    // are only meaningful inside the catalog that owns them.
    public static SourceWardrobe LocalWardrobe(){
        var figure=new SourceWardrobe("HypnoWorker",true);
        var sources=new[]{figure,new SourceWardrobe("Roxanne",true),new SourceWardrobe("LoveHotel",true),
                         new SourceWardrobe("NTRMaster",true),new SourceWardrobe("LoveRoom",true),new SourceWardrobe("Atelier",true),
                         HairSource("本体发型","Manaka"),HairSource("任务试穿","Missions"),HairSource("催眠角色","HypnoCast")};
        var closet=new LocalCloset(sources);
        foreach(var owner in sources)owner.local=closet;
        return figure;
    }

    // LoveRoom's single pieces are exported as Accessory, including garments.
    // Map only identified parts, keeping trims and independently layered panels stackable.
    static string RoomSlot(Item item){
        if(item.group=="套装" || item.group=="状态套装")return "Set";
        if(item.slot!="Accessory")return item.slot;
        if(item.key=="glasses")return "Glasses";
        if(item.parts.Length!=1)return item.slot;
        switch(item.parts[0].Replace("_alt","")){
            case "13085":case "13251":case "13145":case "13182":case "13244":case "13195":case "13274":return "Shirt";
            case "13073":case "13074":case "13108":case "13115":case "13156":case "13194":case "13348":
            case "13091":case "13296":case "13215":case "13293":case "13186":case "13152":case "13256":return "Skirt";
            case "13334":case "13322":case "13197":return "Coat";
            case "13075":case "13080":case "13127":case "13306":case "13162":case "13148":case "13153":return "Outfit";
            case "13111":case "13109":case "13098":case "13307":case "13169":return "Bra";
            case "13097":case "13057":case "13025":case "13099":case "13313":case "13242":case "13166":case "13185":return "Underwear";
            case "13093":case "13117":
            case "13049":case "13218":case "13123":case "13310":case "13228":case "13283":
            case "13199":case "13319":case "13213":case "13211":case "13236":case "13225":return "Shoes";
            case "13142":return "Glasses";
            case "13040":return "Gloves";
            default:return item.slot;
        }
    }

    // Shared by the local picker and E menu. Keep the underlying clips available to playback.
    static readonly HashSet<(string source,string id)> sharedHiddenMotions=new HashSet<(string,string)>{
        ("Roxanne","sharedassets1.assets:2868"), // A01_FloatRing_IdleStandHIgh
        ("Roxanne","sharedassets1.assets:2869"), // A01_FloatRing_Run
        ("Roxanne","sharedassets1.assets:2872"), // A01_FlutterBoard_CrouchIdle
        ("Roxanne","sharedassets1.assets:2877"), // A01_FlutterBoard_IdleStandHIgh
        ("Roxanne","sharedassets1.assets:2878"), // A01_FlutterBoard_Run
        ("Roxanne","sharedassets1.assets:3139"), // BigBoxCrouchIdle
        ("Roxanne","sharedassets1.assets:3159"), // BigBoxIdle
        ("Roxanne","sharedassets1.assets:3140"), // BigBoxRun
        ("Roxanne","sharedassets1.assets:2960"), // Borat_Open
        ("Roxanne","sharedassets1.assets:2959"), // Borat_Close
        ("Roxanne","sharedassets1.assets:2839"), // BoxHold_CrouchIdle
        ("Roxanne","sharedassets1.assets:2844"), // BoxHold_IdleStandHigh
        ("Roxanne","sharedassets1.assets:2845"), // BoxHold_Run_FWD
        ("Roxanne","sharedassets1.assets:2847"), // BoxScrap_CrouchIdle
        ("Roxanne","sharedassets1.assets:2852"), // BoxScrap_IdleStandHigh_Alt
        ("Roxanne","sharedassets1.assets:2853"), // BoxScrap_Run_B_HandWiggle
        ("Roxanne","sharedassets1.assets:3156"), // boxsidecrouch
        ("Roxanne","sharedassets1.assets:3154"), // BoxSideCrouchIdle
        ("Roxanne","sharedassets1.assets:3153"), // Boxsideidle
        ("Roxanne","sharedassets1.assets:3148"), // Boxsiderun
        ("Roxanne","sharedassets1.assets:3145"), // FloatringCrouch
        ("Roxanne","sharedassets1.assets:3149"), // FloatRingCrouch
        ("Roxanne","sharedassets1.assets:3152"), // FloatRingIdle
        ("Roxanne","sharedassets1.assets:3160"), // FloatRingRun
        ("Roxanne","sharedassets1.assets:3155"), // Take 001
        ("Roxanne","sharedassets1.assets:3141"), // Take 001
        ("Roxanne","sharedassets1.assets:3151"), // Take 001
        ("Roxanne","sharedassets1.assets:3158"), // Take 001
        ("Roxanne","sharedassets1.assets:3144"), // Take 001
        ("Roxanne","sharedassets1.assets:2826"), // 00_GirlieRun_Bouncy_Root
        ("Roxanne","sharedassets1.assets:2892"), // 1A_HCB_CrouchIdle
        ("Roxanne","sharedassets1.assets:2895"), // 1A_HCB_Run
        ("Roxanne","sharedassets1.assets:3142"), // 2bpxrun
        ("Roxanne","sharedassets1.assets:3089"), // ClimbUp
        ("Roxanne","sharedassets1.assets:2938"), // Crawl_Idle_00_Base
        ("Roxanne","sharedassets1.assets:3114"), // Crouch_Idle
        ("Roxanne","sharedassets1.assets:3108"), // Crouch_WalkBack
        ("Roxanne","sharedassets1.assets:3112"), // Crouch_WalkBackRight
        ("Roxanne","sharedassets1.assets:3116"), // Crouch_WalkLeft
        ("Roxanne","sharedassets1.assets:3119"), // Crouch_WalkLeftForward
        ("Roxanne","sharedassets1.assets:3122"), // Crouch_WalkRight
        ("Roxanne","sharedassets1.assets:3125"), // Falling
        ("Roxanne","sharedassets1.assets:3162"), // FlotboardCrouch
        ("Roxanne","sharedassets1.assets:3146"), // FlotboardCrouchIdle
        ("Roxanne","sharedassets1.assets:3093"), // JumpOver
        ("Roxanne","sharedassets1.assets:3168"), // JumpPlatformerStart
        ("Roxanne","sharedassets1.assets:3178"), // KA_Crawling_Baby_Idle
        ("Roxanne","sharedassets1.assets:3128"), // LandHigh
        ("Roxanne","sharedassets1.assets:3127"), // LandSoft
        ("Roxanne","sharedassets1.assets:3135"), // Put/Remove_Card
        ("Roxanne","sharedassets1.assets:3066"), // Roll
        ("Roxanne","sharedassets1.assets:3065"), // SCR_Runaway_Fall_Loop
        ("Roxanne","sharedassets1.assets:3121"), // SlideForwardDown
        ("Roxanne","sharedassets1.assets:3083"), // StepUp
        ("Roxanne","sharedassets1.assets:2814"), // WalkFwdHide2
        ("Roxanne","sharedassets1.assets:2787"), // zombie_FD_crawl_F_01
        ("Roxanne","sharedassets1.assets:2788"), // zombie_FD_crawl_idle_01
        ("Roxanne","sharedassets1.assets:2789"), // zombie_sprint_01
        ("Roxanne","sharedassets1.assets:2793"), // zombie_walk_02
        ("Roxanne","sharedassets1.assets:3092"), // EnterLadderTop_Left
        ("Roxanne","sharedassets1.assets:3088"), // EnterLadderBottom_Left
        ("Roxanne","sharedassets1.assets:3101"), // ExitLadderBottom_Left
        ("Roxanne","sharedassets1.assets:3097"), // ExitLadderTop_Left
        ("Roxanne","sharedassets1.assets:3104"), // ExitLadderJumping_Left
        ("Roxanne","sharedassets1.assets:3123"), // Ladder_SlideDown
        ("Roxanne","sharedassets1.assets:3085"), // ClimbLadder_Right
        ("Roxanne","sharedassets1.assets:3082"), // ClimbLadder_Left
        ("Roxanne","sharedassets1.assets:3064"), // IdleLadder_Left
        ("Roxanne","sharedassets1.assets:3076"), // IdleLadder_Right
        ("Roxanne","sharedassets1.assets:2891"), // 1A(Equip)_HCB_Start
        ("Roxanne","sharedassets1.assets:3011"), // Blindfold_Animation
        ("Roxanne","sharedassets1.assets:3131"), // Death
        ("Roxanne","sharedassets1.assets:2821"), // Fire
        ("Roxanne","sharedassets1.assets:2943"), // FlauntLowerTop
        ("Roxanne","sharedassets1.assets:2944"), // FlauntMagliette
    };
    internal static bool HiddenInMotionMenus(string source,string id)=>sharedHiddenMotions.Contains((source,id));

    sealed partial class LocalCloset {
        public readonly SourceWardrobe[] Sources;
        public SourceWardrobe Figure=>Sources[0];
        readonly SourceWardrobe atelier;
        bool closing;
        public LocalCloset(SourceWardrobe[] sources){
            Sources=sources;
            atelier=sources.First(s=>s.source=="Atelier");
        }
        public void KeepSharedMaterials(HashSet<Material> active){
            if(closing)return;
            foreach(var obj in atelier.worn.Values)
                foreach(var node in obj.nodes.Values)active.UnionWith(node.sharedMaterials);
        }
        bool outerHidden;
        public bool OuterHidden {get=>outerHidden;set=>outerHidden=value;}

        // The Manaka preview already contains this accessory, including its companion meshes.
        // Register it with the local Manaka catalog before applying the starter clothes.
        static void RegisterHipProp(SourceWardrobe owner,MissionsPreview preview){
            var hips=preview.Model.GetBoneTransform(HumanBodyBones.Hips);
            var mount=hips?hips.Find("Anal/RotateTarget/otinpo"):null;
            if(!mount)return;
            var renderers=mount.GetComponentsInChildren<Renderer>(true);
            if(renderers.Length==0)return;
            foreach(var r in renderers)r.forceRenderingOff=true;
            var prop=new Item{
                key="ManakaHipProp",name="髋部道具",group="装备道具",slot="Accessory",
                parts=renderers.Select((r,i)=>"ManakaHipProp/"+i).ToArray(),mounted=renderers
            };
            owner.catalog.items=owner.catalog.items.Concat(new[]{prop}).ToArray();
        }

        public void Open(MissionsPreview preview){
            foreach(var owner in Sources){
                if(owner.hairFolder!=null)owner.OpenHair(preview);
                else owner.OpenSource(preview);
                if(owner.hairFolder=="Manaka")RegisterHipProp(owner,preview);
                owner.outerParts.Clear();
                foreach(var item in owner.catalog.items){
                    if(owner.source=="LoveRoom")item.slot=RoomSlot(item);
                    if(item.slot=="Set")continue;
                    foreach(var part in item.parts){
                        if(!owner.pieces.ContainsKey(part))owner.pieces.Add(part,item);
                        if(OuterLayer(item.slot))owner.outerParts.Add(part);
                    }
                }
            }
            // All sources must capture the same original renderers before adding clothes.
            IndexCatalogs();
            Sources.First(x=>x.source=="Roxanne").OpenActor();
        }
        public void Close(){
            closing=true;
            try{
                foreach(var owner in Sources){
                    owner.CloseSource();
                    owner.pieces.Clear();
                }
            }finally{closing=false;}
            entries.Clear();
            results.Clear();
            outerHidden=false;
        }

        public void StopOthers(SourceWardrobe current){
            foreach(var owner in Sources)
                if(owner!=current && owner.playing!=null)owner.Stop();
        }

        // Never compare raw IDs between two sources, even for alternate meshes.
        static bool Replaces(SourceWardrobe a,Item next,SourceWardrobe b,Item old){
            if(a==b && a.SamePiece(next,old))return true;
            // Split pairs and layered skirt panels from one dress can coexist.
            if(a==b && a.source=="LoveRoom" && next.slot==old.slot && (next.slot=="Skirt" || next.slot=="Shoes")){
                if(a.catalog.items.Any(kit=>kit.slot=="Set" && kit.parts.Contains(next.parts[0]) && kit.parts.Contains(old.parts[0])))return false;
            }
            return Conflict(next,old);
        }
        // A shoes-and-stockings look can sit over a complete outfit.
        bool LegwearSet(SourceWardrobe owner,Item item){
            return owner==atelier && item.slot=="Set" && item.parts.Length>0 &&
                item.parts.All(id=>owner.pieces.TryGetValue(id,out var p) && (p.slot=="Shoes" || p.slot=="Stockings"));
        }
        public void Replace(SourceWardrobe owner,Item item){
            bool kit=item.slot=="Set";
            bool legwear=LegwearSet(owner,item);
            if(item.parts.Any(owner.outerParts.Contains))outerHidden=false;
            foreach(var other in Sources){
                foreach(var obj in other.worn.Values.ToArray()){
                    // Single items temporarily override matching pieces in the base set.
                    if(obj.item.slot=="Set"){
                        if(kit && (!legwear || LegwearSet(other,obj.item)))other.Remove(obj.item.key);
                    }else if(kit?item.parts.Any(id=>owner.pieces.TryGetValue(id,out var part) && Replaces(owner,part,other,obj.item))
                                :Replaces(owner,item,other,obj.item)){
                        other.Remove(obj.item.key);
                    }
                }
            }
        }
        bool Overridden(SourceWardrobe owner,Item piece,Outfit kit){
            foreach(var other in Sources)
                foreach(var obj in other.worn.Values){
                    if(obj==kit)continue;
                    if(obj.item.slot!="Set" && Replaces(other,obj.item,owner,piece))return true;
                    if(LegwearSet(other,obj.item) && obj.item.parts.Any(id=>Replaces(other,other.pieces[id],owner,piece)))return true;
                }
            return false;
        }

        public void Refresh(){
            bool hairChanged=false;
            foreach(var owner in Sources){
                owner.SweepSource();
                var hidden=new HashSet<string>();
                foreach(var obj in owner.worn.Values){
                    if(obj.color==0)continue;
                    var ids=obj.item.variants[obj.color-1].hide;
                    if(ids!=null)hidden.UnionWith(ids);
                }
                foreach(var obj in owner.worn.Values){
                    bool kit=obj.item.slot=="Set";
                    foreach(var node in obj.nodes){
                        Item part=obj.item;
                        if(kit)owner.pieces.TryGetValue(node.Key,out part);
                        bool replaced=kit && part!=null && Overridden(owner,part,obj);
                        // Keep animation-controlled enabled flags separate from wardrobe visibility.
                        node.Value.forceRenderingOff=replaced || obj.omitted.Contains(node.Key) || hidden.Contains(node.Key)
                            || (outerHidden && owner.outerParts.Contains(node.Key));
                        if(part?.slot=="Hair" && !node.Value.forceRenderingOff)hairChanged=true;
                    }
                }
            }
            foreach(var h in Figure.hair)if(h)h.forceRenderingOff=hairChanged;
        }

        public void DrawPieces(SourceWardrobe owner,Outfit obj){
            GUILayout.Label("套装部件  ·  替换后卸下单件可恢复原件");
            var drawn=new HashSet<Item>();
            foreach(var pair in obj.nodes){
                if(!owner.pieces.TryGetValue(pair.Key,out var piece) || !drawn.Add(piece))continue;
                bool show=!obj.omitted.Contains(pair.Key);
                string state=show?"隐藏":"恢复";
                if(Overridden(owner,piece,obj))state+="原件（已替换）";
                else if(show && pair.Value.forceRenderingOff)state+="原件（暂不可见）";
                if(Button(state+"  ·  "+piece.name)){
                    foreach(string part in piece.parts){
                        if(show)obj.omitted.Add(part);
                        else obj.omitted.Remove(part);
                    }
                    Refresh();
                }
            }
        }

        static readonly string[] clothes={"全部","套装","上衣","下装","外套","连体装","泳衣","胸衣","内裤","袜类","鞋类","发型","头饰","眼镜","颈饰","配饰"};
        static readonly string[] tools={"全部","手持","随身道具","装备道具","特殊道具","放置道具","效果","掉落物"};
        const int PageSize=16;
        // Hide only the manual buttons in this list. Locomotion, props and the E menu use the full catalog.
        static readonly HashSet<(string source,string id)> hiddenMotionButtons=new HashSet<(string,string)>{
            ("NTRMaster","sharedassets0.assets:713"), // HandBat_Walk
            ("Roxanne","sharedassets1.assets:3138"), // 2boxwalk
            ("Roxanne","sharedassets1.assets:2856"), // A00_BoxSide_CrouchWalk
            ("Roxanne","sharedassets1.assets:2862"), // A00_BoxSide_Walk
            ("Roxanne","sharedassets1.assets:2871"), // A00_FlutterBoard_Walk
            ("Roxanne","sharedassets1.assets:2864"), // A01_FloatRing_CrouchWalk
            ("Roxanne","sharedassets1.assets:2870"), // A01_FloatRing_Walk
            ("Roxanne","sharedassets1.assets:2873"), // A01_FlutterBoard_CrouchWalk
            ("Roxanne","sharedassets1.assets:2840"), // BoxHold_CrouchWalk_FWD
            ("Roxanne","sharedassets1.assets:2846"), // BoxHold_Walk_FWD
            ("Roxanne","sharedassets1.assets:2848"), // BoxScrap_CrouchWalk_FWD
            ("Roxanne","sharedassets1.assets:2854"), // BoxScrap_Walk_Alt
            ("Roxanne","sharedassets1.assets:3157"), // FloatRingWalk
            ("Roxanne","sharedassets1.assets:2893"), // 1A_HCB_CrouchWalk
            ("Roxanne","sharedassets1.assets:2896"), // 1A_HCB_WalkLow
            ("Roxanne","sharedassets1.assets:3109"), // Crouch_Walk
        };
        static readonly string[] designGroups={"全部","套装","上衣","下装","丝袜","鞋类","手套","配饰"};
        static readonly string[] faceGroups={"全部","静态表情","动态表情"};
        const int Clothing=0, Designs=1, Tools=2, Motion=3, Expressions=4, Wearing=5, FigurePage=6;
        public GearActionMenu.Entry[] missionActions=Array.Empty<GearActionMenu.Entry>();
        public GearActionMenu.Entry[] faceEntries=Array.Empty<GearActionMenu.Entry>();
        public Func<GearActionMenu.Entry> selectedExpression;
        public Action clearExpressions;
        public Action<GearActionMenu.Entry> perform;
        class Entry {
            public SourceWardrobe owner;
            public Item item;
            public Clip clip;
            public GearActionMenu.Entry mission;
            public GearActionSet set;
            public string Name=>set?.title??item?.name??clip?.name??mission.title;
            public int page;
            public string category,keywords;
        }
        readonly List<Entry> entries=new List<Entry>(),results=new List<Entry>();
        string[] sourceLabels,commonLabels,toolLabels,motionLabels,faceSourceLabels;
        SourceWardrobe[] faceSources,motionSources,toolSources;
        string[] motionSourceLabels;
        int section,group,sourceIndex,faceSourceIndex,roleIndex,page;
        string query="";
        bool filtering,dirty;
        GUIStyle itemStyle;
        readonly string[] tabs={"衣柜","情趣","道具","动作","表情","已穿","外形"};
        int lastTotal=-1;

        static string Category(Item it){
            if(propGroups.Contains(it.group))return it.group=="道具"?"装备道具":it.group;
            switch(it.slot){
                case "Set":return "套装";
                case "Shirt":return "上衣";
                case "Skirt":return "下装";
                case "Coat":return "外套";
                case "Outfit":return "连体装";
                case "Swimsuit":return "泳衣";
                case "Bra":return "胸衣";
                case "Underwear":return "内裤";
                case "Stockings":return "袜类";
                case "Shoes":return "鞋类";
                case "Hair":return "发型";
                case "Headband":return "头饰";
                case "Glasses":return "眼镜";
                case "Necklace":return "颈饰";
                default:return it.group=="项链颈饰"?"颈饰":"配饰";
            }
        }
        // Mirror Play's standalone branches. Body motions can carry their own facial curves.
        static bool StandaloneFace(Clip clip)=>clip!=null && string.IsNullOrEmpty(clip.part)
            && (clip.faceOnly || !string.IsNullOrEmpty(clip.face));
        static string FaceGroup(Clip clip){
            // LoveRoom presets last one second but have only a single key per curve.
            bool animated=!string.IsNullOrEmpty(clip.facePath) || (clip.samples?.Length??0)>1
                || (clip.facial!=null && clip.facial.Any(c=>(c.values?.Length??0)>1));
            return faceGroups[animated?2:1];
        }
        void IndexCatalogs(){
            section=group=sourceIndex=faceSourceIndex=roleIndex=page=0;
            query="";filtering=false;dirty=true;
            sourceLabels=new[]{"全部来源"}.Concat(Sources.Select(x=>x.source=="HypnoWorker"?"催眠试穿":x.source=="NTRMaster"?"NTR Master":x==atelier?"情趣衣柜":x.source)).ToArray();
            commonLabels=sourceLabels.Take(1+Sources.TakeWhile(x=>x.hairFolder==null).Count()).ToArray();
            foreach(var owner in Sources){
                string prefix=owner.source+" "+owner.hairFolder+" "+sourceLabels[Array.IndexOf(Sources,owner)+1]+" ";
                if(owner.hairFolder=="Missions"){
                    foreach(var action in missionActions)
                        entries.Add(new Entry{owner=owner,mission=action,page=Motion,category=action.category,
                            keywords=prefix+"Secret Missions "+action.category+" "+action.title+" "+action.id});
                }
                foreach(var it in owner.catalog.items){
                    string cat=Category(it);
                    string itemPrefix=it.mounted!=null?"本体 Manaka ":prefix;
                    entries.Add(new Entry{owner=owner,item=it,page=propGroups.Contains(it.group)?Tools:Clothing,
                        category=cat,keywords=itemPrefix+cat+" "+it.name+" "+it.group+" "+it.shop+" "+it.gate+" "+it.key});
                }
                foreach(var clip in owner.catalog.animations){
                    if(clip.hidden)continue;
                    bool facial=StandaloneFace(clip);
                    if(!facial && (HiddenInMotionMenus(owner.source,clip.id) ||
                        hiddenMotionButtons.Contains((owner.source,clip.id))))continue;
                    string category=facial?FaceGroup(clip):clip.group;
                    entries.Add(new Entry{owner=owner,clip=clip,page=facial?Expressions:Motion,category=category,
                        keywords=prefix+category+" "+clip.group+" "+clip.name+" "+clip.gate+" "+clip.face});
                }
            }
            // Fold only after player visibility and equipment exclusions have been applied.
            foreach(var groupRows in entries.Where(e=>e.page==Motion)
                .GroupBy(e=>GearActionSet.Find(e.mission?.source??e.owner.source,e.mission?.id??e.clip.id))
                .Where(g=>g.Key!=null).ToArray()){
                var set=groupRows.Key;
                var primary=groupRows.FirstOrDefault(e=>(e.mission?.id??e.clip.id)==set.parts[0].menu);
                if(primary==null)continue;
                primary.set=set;

                primary.keywords=set.title+" "+string.Join(" ",groupRows.Select(e=>e.keywords+" "+e.clip?.id))+" "+
                    string.Join(" ",set.parts.Select(p=>p.label));
                if(set.source=="Roxanne" && (set.title=="宽裙提放" || set.title=="窄裙提放"))
                    primary.keywords+=" 撩裙 提裙 掀裙 后裙摆";
                foreach(var member in groupRows)if(member!=primary)entries.Remove(member);
            }
            toolSources=Sources.Where(s=>entries.Any(x=>x.owner==s && x.page==Tools)).ToArray();
            toolLabels=new[]{sourceLabels[0]}.Concat(toolSources.Select(s=>s.hairFolder=="Manaka"?"本体":sourceLabels[Array.IndexOf(Sources,s)+1])).ToArray();
            motionLabels=new[]{"全部"}.Concat(entries.Where(x=>x.page==Motion).Select(x=>x.category).Distinct()).ToArray();
            motionSources=Sources.Where(s=>entries.Any(x=>x.owner==s && x.page==Motion)).ToArray();
            motionSourceLabels=new[]{sourceLabels[0]}.Concat(motionSources.Select(x=>sourceLabels[Array.IndexOf(Sources,x)+1])).ToArray();
            faceSources=entries.Where(x=>x.page==Expressions).Select(x=>x.owner).Distinct().ToArray();
            faceSourceLabels=new[]{sourceLabels[0]}.Concat(faceSources.Select(x=>sourceLabels[Array.IndexOf(Sources,x)+1])).ToArray();
            entries.Sort((a,b)=>{
                int order=a.page.CompareTo(b.page);
                if(order!=0)return order;
                var labels=a.page==Clothing?clothes:a.page==Tools?tools:a.page==Expressions?faceGroups:motionLabels;
                order=Array.IndexOf(labels,a.category).CompareTo(Array.IndexOf(labels,b.category));
                return order!=0?order:StringComparer.OrdinalIgnoreCase.Compare(a.Name,b.Name);
            });
        }
        string[] Groups=>section==Designs?designGroups:section==Clothing?clothes:section==Tools?tools:section==Motion?motionLabels:section==Expressions?faceGroups:Array.Empty<string>();
        void Restart(ref Vector2 scroll,bool keepFocus=false){
            selectedRisk=null;dirty=true;page=0;scroll=Vector2.zero;
            foreach(var owner in Sources)owner.detail="";
            if(!keepFocus)Figure.FocusOff();
        }
        void Filter(){
            if(!dirty && section!=Wearing)return;
            dirty=false;results.Clear();
            string category=group==0?null:Groups[group];
            string term=query.Trim();
            foreach(var row in entries){
                if(section==Wearing){
                    if(row.item==null || !row.owner.worn.ContainsKey(row.item.key))continue;
                }else if(section==Designs){
                    if(row.owner!=atelier || row.item==null)continue;
                    string label=row.item.slot=="Stockings"?"丝袜":row.item.slot=="Gloves"?"手套":
                        row.item.slot=="Headband"?"配饰":row.category;
                    if(category!=null && category!=label)continue;
                }else if(section==Expressions){
                    if(row.page!=Expressions || (faceSourceIndex>0 && row.owner!=faceSources[faceSourceIndex-1]))continue;
                    if(category!=null && row.category!=category)continue;
                }else{
                    if(row.page!=section || (sourceIndex>0 && row.owner!=Sources[sourceIndex-1]))continue;
                    if(category!=null && row.category!=category && !(category=="套装" && row.item?.group=="套装"))continue;
                    if(section==Clothing && roleIndex>0 && !row.owner.catalog.roles[roleIndex-1].keys.Contains(row.item.key))continue;
                }
                if(term.Length==0 || row.keywords.IndexOf(term,StringComparison.OrdinalIgnoreCase)>=0)results.Add(row);
            }
        }
        bool RowButton(string label,bool active){
            if(itemStyle==null)itemStyle=new GUIStyle(GUI.skin.button){alignment=TextAnchor.MiddleLeft,wordWrap=true,padding=new RectOffset(10,8,5,5)};
            var bg=GUI.backgroundColor;
            if(active)GUI.backgroundColor=new Color(.35f,.95f,.86f);
            bool clicked=GUILayout.Button(label,itemStyle,GUILayout.MinWidth(90),GUILayout.ExpandWidth(true),GUILayout.MinHeight(48));
            GUI.backgroundColor=bg;
            return clicked;
        }
        public bool ItemButton(SourceWardrobe owner,Item item,bool active){
            string action=active?"卸下":item.floor?"摆放":propGroups.Contains(item.group)?"装备":"试穿";
            string name=item.name.Length>24?item.name.Replace("_","_ "):item.name;
            string label=action+"   "+name+"\n"+Category(item)+"   ·   "+(item.mounted!=null?"本体":owner==atelier?"情趣衣柜":owner.source);
            return RowButton(label,active);
        }
        void DrawFilters(ref Vector2 scroll){
            var options=section==Expressions?faceSourceLabels:section==Motion?motionSourceLabels:section==Tools?toolLabels:sourceLabels;
            int current=section==Expressions?faceSourceIndex:sourceIndex;
            if(section==Motion && current>0)current=Array.IndexOf(motionSources,Sources[current-1])+1;
            if(section==Tools && current>0)current=Array.IndexOf(toolSources,Sources[current-1])+1;
            int next=GUILayout.SelectionGrid(current,options,3,GUILayout.Height(32*((options.Length+2)/3)));
            if(next!=current){
                if(section==Expressions)faceSourceIndex=next;
                else if(section==Motion && next>0)sourceIndex=Array.IndexOf(Sources,motionSources[next-1])+1;
                else if(section==Tools && next>0)sourceIndex=Array.IndexOf(Sources,toolSources[next-1])+1;
                else sourceIndex=next;
                if(section==Clothing && sourceIndex>=commonLabels.Length)group=Array.IndexOf(clothes,"发型");
                roleIndex=0;Restart(ref scroll);
            }
            if(section==Clothing && sourceIndex>0){
                var labels=Sources[sourceIndex-1].roleTitles;
                if(labels!=null){
                    GUILayout.Label("角色衣柜");
                    int selected=GUILayout.SelectionGrid(roleIndex,labels,4,GUILayout.Height(32*((labels.Length+3)/4)));
                    if(selected!=roleIndex){roleIndex=selected;Restart(ref scroll);}
                }
            }
            if(section==Motion){
                int selected=GUILayout.SelectionGrid(group,motionLabels,4,GUILayout.Height(32*((motionLabels.Length+3)/4)));
                if(group!=selected){group=selected;Restart(ref scroll);}
            }
            if(Button("查看结果")){filtering=false;scroll=Vector2.zero;}
        }
        void DrawSearch(ref Vector2 scroll){
            GUILayout.BeginHorizontal();
            if(section!=Wearing && section!=Designs){
                string label=section==Expressions?faceSourceLabels[faceSourceIndex]:sourceLabels[sourceIndex];
                if(section==Tools && sourceIndex>0 && Sources[sourceIndex-1].hairFolder=="Manaka")label="本体";
                if(section==Clothing && roleIndex>0)label=Sources[sourceIndex-1].roleTitles[roleIndex];
                if(GUILayout.Button(filtering?"收起筛选":label+" ▾",GUILayout.Width(112),GUILayout.Height(31))){
                    filtering=!filtering;scroll=Vector2.zero;Figure.FocusOff();
                }
            }
            GUI.SetNextControlName("LocalGearSearch");
            string next=GUILayout.TextField(query,60,GUILayout.Height(31),GUILayout.MinWidth(60),GUILayout.ExpandWidth(true));
            if(next!=query){query=next;Restart(ref scroll,true);}
            Figure.EditingSearch=GUI.GetNameOfFocusedControl()=="LocalGearSearch";
            if(GUILayout.Button("清空",GUILayout.Width(56),GUILayout.Height(31))){query="";Restart(ref scroll);}
            GUILayout.EndHorizontal();
            if(query.Length==0 && Event.current.type==EventType.Repaint){
                var r=GUILayoutUtility.GetLastRect();
                r.xMin+=section==Wearing || section==Designs?10:124;r.xMax-=66;
                if(!Figure.EditingSearch)GUI.Label(r,section==Expressions?"搜索表情或来源":"搜索名称、来源或部位");
            }
        }
        void DrawLoop(){
            Figure.stage.DrawStateMode();
            if(Figure.stage.UsingStates)return;
            bool repeat=GUILayout.Toggle(Figure.loop,"循环",GUILayout.Width(62),GUILayout.Height(30));
            if(repeat!=Figure.loop){
                if(Figure.stage.MissionSelection!=null)Figure.stage.SetSourceLoop(repeat);
                foreach(var owner in Sources){
                    owner.loop=repeat;
                    if(owner.playing!=null && !owner.playing.faceOnly && owner.expression<0 && string.IsNullOrEmpty(owner.playing.part))
                        owner.stage.SetSourceLoop(repeat);
                }
            }
        }
        void FaceControls(ref string status){
            var manual=selectedExpression?.Invoke();
            var active=faceSources.FirstOrDefault(x=>StandaloneFace(x.playing));
            GUILayout.BeginHorizontal();
            bool enabled=GUI.enabled;
            GUI.enabled=enabled && (active!=null || manual!=null);
            if(Button("恢复动作表情")){
                if(manual!=null)perform(faceEntries.First(e=>e.source=="LoveRoom" && e.id=="preset-0"));
                else status=active.Run(active.Stop,"已恢复默认表情");
            }
            GUI.enabled=enabled;
            DrawLoop();
            GUILayout.EndHorizontal();
        }
        void FaceButton(Entry row,ref string status){
            var owner=row.owner;
            var clip=row.clip;
            var entry=faceEntries.FirstOrDefault(e=>e.source==owner.source && e.id==clip.id);
            bool active=entry!=null?selectedExpression?.Invoke()==entry:owner.playing==clip;
            string label=(active?"当前   ":"")+clip.name.Replace("_","_ ")+"\n"+row.category+"   ·   "+owner.source;
            if(!string.IsNullOrEmpty(clip.gate))label+="   ·   "+clip.gate;
            if(!RowButton(label,active))return;
            if(entry!=null)perform(active?faceEntries.First(e=>e.source=="LoveRoom" && e.id=="preset-0"):entry);
            else status=active?owner.Run(owner.Stop,"已恢复默认表情"):owner.Run(()=>owner.Play(clip),clip.name);
        }
        void Controls(ref string status){
            GUILayout.BeginHorizontal();
            if(Button("停止动作")){
                clearExpressions?.Invoke();
                StopOthers(null);Figure.stage.Stop();status="已停止动作";
            }
            DrawLoop();
            if(Button(outerHidden?"显示外衣":"隐藏外衣")){outerHidden=!outerHidden;Refresh();}
            if(Button("卸下全部")){
                status=Figure.Run(()=>{
                    StopOthers(null);outerHidden=false;
                    foreach(var owner in Sources){
                        foreach(var key in owner.worn.Keys.ToArray())owner.Remove(key);
                        owner.detail="";
                    }
                },"已卸下全部装备");
            }
            GUILayout.EndHorizontal();
            foreach(var owner in Sources){
                owner.DeviceControls();
                if(owner.playing==null || !owner.playing.manual)continue;
                GUILayout.Label(owner.playing.name+"    "+Mathf.RoundToInt(owner.manualWeight)+"%");
                owner.manualWeight=GUILayout.HorizontalSlider(owner.manualWeight,0,100);
                owner.UpdateLocal(0);
            }
        }
        void DrawPages(ref Vector2 scroll){
            int count=Math.Max(1,(results.Count+PageSize-1)/PageSize);
            page=Math.Min(page,count-1);
            if(count==1){GUILayout.Label(results.Count+" 项");return;}
            GUILayout.BeginHorizontal();
            bool enabled=GUI.enabled;
            GUI.enabled=enabled && page>0;
            if(Button("上一页")){page--;scroll=Vector2.zero;Figure.FocusOff();}
            GUI.enabled=enabled;
            GUILayout.Label("   "+results.Count+" 项     "+(page+1)+" / "+count,GUILayout.Width(146));
            GUI.enabled=enabled && page+1<count;
            if(Button("下一页")){page++;scroll=Vector2.zero;Figure.FocusOff();}
            GUI.enabled=enabled;
            GUILayout.EndHorizontal();
        }
        public void Draw(ref Vector2 scroll,ref string status){
            int total=0;
            foreach(var owner in Sources)total+=owner.worn.Count;
            if(total!=lastTotal){
                tabs[Wearing]="已穿 "+total;
                lastTotal=total;
            }
            int next=GUILayout.Toolbar(section,tabs,GUILayout.Height(34));
            if(section!=next){
                section=next;group=roleIndex=0;query="";filtering=false;
                if(section==Motion){
                    if(sourceIndex>0 && !motionSources.Contains(Sources[sourceIndex-1]))sourceIndex=0;
                }else if(section==Tools){
                    if(sourceIndex>0 && !toolSources.Contains(Sources[sourceIndex-1]))sourceIndex=0;
                }else if(section!=Clothing && sourceIndex>0 && (sourceIndex>=commonLabels.Length || Sources[sourceIndex-1]==atelier))sourceIndex=0;
                else if(section==Clothing && sourceIndex>=commonLabels.Length)group=Array.IndexOf(clothes,"发型");
                Restart(ref scroll);
            }
            if(section==FigurePage){
                Figure.EditingSearch=false;
                Figure.HighlightControl();
                Figure.DrawFigure(ref scroll,ref status);return;
            }
            if(section==Clothing || section==Tools || section==Designs || section==Expressions){
                var labels=Groups;
                int columns=section==Expressions?3:4;
                int selected=GUILayout.SelectionGrid(group,labels,columns,GUILayout.Height(31*((labels.Length+columns-1)/columns)));
                if(selected!=group){
                    if(section==Clothing && sourceIndex>=commonLabels.Length && labels[selected]!="发型")sourceIndex=0;
                    group=selected;query="";filtering=false;Restart(ref scroll);
                }
            }else if(section==Motion && Button("动作分类  ·  "+motionLabels[group]+" ▾")){
                filtering=!filtering;scroll=Vector2.zero;Figure.FocusOff();
            }
            DrawSearch(ref scroll);
            if(filtering){
                scroll=GUILayout.BeginScrollView(scroll);
                DrawFilters(ref scroll);
                GUILayout.EndScrollView();return;
            }
            if(section!=Expressions){
                GUILayout.BeginHorizontal();
                if(GUILayout.Button(editRisk?"返回试穿":"丈夫警觉",GUILayout.Height(30),GUILayout.Width(110))){
                    editRisk=!editRisk;selectedRisk=null;scroll=Vector2.zero;Figure.FocusOff();
                }
                GUILayout.Label(editRisk?GearRiskRules.Message:GearRiskRules.DebugLine);
                GUILayout.EndHorizontal();
                if(editRisk){DrawRisks(ref scroll);return;}
            }
            if(section==Expressions)FaceControls(ref status);
            else Controls(ref status);
            if(section==Motion){
                foreach(var owner in Sources)owner.DrawTrackBar();
                Figure.stage.DrawMotionBar();
                if(Figure.stage.DrawRoutes())return;
            }
            Filter();
            DrawPages(ref scroll);
            scroll=GUILayout.BeginScrollView(scroll);
            if(results.Count==0)GUILayout.Label(section==Wearing && query.Length==0?"还没有穿戴装备":"未找到匹配项，请调整分类或筛选");
            for(int i=page*PageSize;i<Math.Min(results.Count,(page+1)*PageSize);i++){
                var row=results[i];
                if(row.page==Expressions)FaceButton(row,ref status);
                else if(row.set!=null){
                    var set=row.set;
                    string label=set.title+"  ·  "+set.parts.Length+" 段\n"+set.source+"   ·   "+row.category;
                    if(!string.IsNullOrEmpty(row.clip?.gate))label+=" · "+row.clip.gate;
                    bool bat=row.clip?.part=="n4798" && set.source=="NTRMaster";
                    if(RowButton(label,bat?row.owner.batAuto:Figure.stage.InSet(set))){
                        clearExpressions?.Invoke();
                        if(row.mission!=null)perform(row.mission);
                        else if(bat)status=row.owner.Run(()=>row.owner.BatState("Equip"),set.title);
                        else status=row.owner.Run(()=>row.owner.Play(row.clip),set.title);
                        Figure.stage.OpenSet(set);
                    }
                }
                else if(row.mission!=null){
                    bool active=Figure.stage.MissionSelection==row.mission.id;
                    if(RowButton(row.mission.title+"\n"+row.category+"   ·   "+row.owner.source,active))perform(row.mission);
                }
                else if(row.clip!=null)row.owner.DrawClip(row.clip,ref status);
                else row.owner.DrawItem(row.item,ref status);
            }
            GUILayout.EndScrollView();
        }
    }
}
