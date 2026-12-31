using UnityEngine;
using System.Collections.Generic;
using ExposureUnnoticed2.Object3D.Player.Scripts;
using ExposureUnnoticed2.Object3D.Player.Scripts.Clothes;
using ExposureUnnoticed2.Object3D.IngameManager;
using ExposureUnnoticed2.Object3D.InteractArea;
using ExposureUnnoticed2.Scripts.Save;

[DefaultExecutionOrder(250)]
public partial class GearLab : MonoBehaviour {
    public PlayerController player;
    public Camera view;
    public GearInventory gear;
    public CoatController coat;
    PlayerAvatarObjectReferencer avatar;
    AssetReferencer db;
    readonly Dictionary<GameObject,bool> initial=new Dictionary<GameObject,bool>();
    readonly HashSet<GameObject> stockingSlots=new HashSet<GameObject>();
    readonly HashSet<GameObject> owned=new HashSet<GameObject>();
    readonly Dictionary<string,string> labels=new Dictionary<string,string>();
    string Label(string key,string fallback) => !string.IsNullOrEmpty(key) && labels.TryGetValue(key,out var label) ? label : fallback;
    readonly List<SelestiaOutfit> imports=new List<SelestiaOutfit>();
    SelekaPreview seleka;
    readonly MissionsPreview missions=new MissionsPreview();
    bool? savedStrafe;
    // Keep the original page IDs and catalogs available to the shared wardrobe.
    static readonly bool ShowLegacyPages=false;
    const int MissionsTab=6, SelekaPlayerTab=7, RoxanneTab=8, HypnoTab=9, ManakaTab=10, CastTab=11;
    readonly SourceWardrobe adapted=SourceWardrobe.LocalWardrobe();
    readonly SourceWardrobe hypno=new SourceWardrobe("HypnoWorker");
    readonly SourceWardrobe castWardrobe=new SourceWardrobe("HypnoCast");
    bool SourceTab=>tab==CastTab || tab==RoxanneTab || tab==HypnoTab || tab==ManakaTab;
    SourceWardrobe Wardrobe=>tab==CastTab?castWardrobe:tab==ManakaTab?adapted:tab==HypnoTab?hypno:roxanne;
    readonly SourceWardrobe roxanne=new SourceWardrobe("Roxanne");
    readonly SelekaPlayerSource selekaPlayer=new SelekaPlayerSource();
    bool PreviewPage=>tab==MissionsTab || tab==SelekaPlayerTab || SourceTab;
    void CloseStage(bool keepItems=false){
        ReleaseActions();
        if(player && player.Locomotion){
            player.Locomotion.EditingGearSearch=false;
            if(savedStrafe.HasValue)player.Locomotion.IsStrafe=savedStrafe.Value;
        }
        savedStrafe=null;
        roxanne.Close();hypno.Close();castWardrobe.Close();
        adapted.Close();
        missions.Close();
        if(!keepItems || !selekaPlayer.IsLive)selekaPlayer.Close();
    }
    void SelectPage(int index){
        if(!ShowLegacyPages && index!=ManakaTab)return;
        if(PreviewPage)CloseStage(index!=SelekaPlayerTab);
        else ReleaseActions();
        tab=index;scroll=Vector2.zero;
        if(!PreviewPage)return;
        try{
            bool previous=index==SelekaPlayerTab;
            if(previous){
                if(selekaPlayer.IsLive){status="前作装备 · 当前角色";return;}
                if(!selekaPlayer.Load()){status="未读取到前作实物 · 仅配置";return;}
                if(selekaPlayer.AttachCurrent(avatar.Animator)){
                    status="当前角色 · 换页保留，重置时卸下";return;
                }
            }
            // Only motion previews require a separate mannequin.
            var replaced=new List<GameObject>(avatar.Costumes){avatar.Coat,avatar.BottleWater};
            replaced.AddRange(stockingSlots);
            foreach(var entry in avatar.CosplayControllers)
                if(entry!=null && entry.parts!=null)replaced.AddRange(entry.parts);
            missions.Open(avatar.Animator,view,GameObject.Find("Studio floor"),replaced,previous || SourceTab,previous || SourceTab,
                hairRoot:originalHair,hairHidden:hairHidden);
            if(missions.Model)GearLabLook.ThinLines(missions.Model.transform);
            if(SourceTab)Wardrobe.Open(missions);
            if(previous)selekaPlayer.Attach(missions);
            else savedStrafe=player.Locomotion.IsStrafe;
            status=tab==ManakaTab?"跨来源混搭 · 在「已穿」管理单件和套装":previous?"独立副本 · 离开本页恢复原视图":"穿好即可移动 · Tab 隐藏面板";
        }catch(System.Exception ex){
            CloseStage();tab=-1;status="试穿载入失败 · "+ex.Message;
            Debug.LogException(ex);
        }
    }
    GameObject originalHair;
    bool hairHidden;
    readonly GearCatalog catalog=new GearCatalog(),previousCatalog=new GearCatalog();
    int previousPage;
    static readonly string[] previousTabs={"服装与发型","动作与道具"};
    int tab=-1,series;
    float distance=3.1f,angle,tilt=5;
    Vector2 scroll;
    string status="测试购买不扣款，不写入正式存档";
    Font font;
    bool visible=true;
    float Scale=>Mathf.Clamp(Screen.height/840f,0.66f,1.5f);
    float Width=>Mathf.Min(Screen.width*0.48f,430*Scale);
    public bool Busy=>gear.ActiveAction!=0 || player.State.IsArmAction;
    GearLabLook studioLook;
    bool closeUp;
    void OnEnable(){
        if(studioLook)studioLook.enabled=true;
        if(actionMenu)actionMenu.gameObject.SetActive(true);
        // Start initializes the avatar on first entry. OnDisable releases the preview.
        if(avatar!=null && !PreviewPage)SelectPage(ManakaTab);
    }
    void Start() {
        if(view){
            studioLook=view.GetComponent<GearLabLook>();
            if(!studioLook)studioLook=view.gameObject.AddComponent<GearLabLook>();
            studioLook.enabled=true;
        }
        db=AssetReferencer.Catalog;
        var table=Resources.Load<TextAsset>("dictionary");
        if(table) foreach(var line in table.text.Split('\n')) {
            var cells=line.Split('\t');
            if(cells.Length>4 && !string.IsNullOrWhiteSpace(cells[4])) labels[cells[1]]=cells[4];
        }
        player.Initialize();
        GearLabLook.ThinLines(player.transform);
        player.CharacterController.minMoveDistance=0;
        avatar=player.PlayerAvatarObjectReferencer;
        gear=player.GetComponent<GearInventory>();
        gear.ExternalInventory=true;
        var target=SelestiaOutfit.Body(avatar.transform);
        seleka=gameObject.AddComponent<SelekaPreview>();
        seleka.Init(avatar.Animator,player.transform);
        foreach(var child in avatar.GetComponentsInChildren<Transform>(true))
            if(child.name=="Hair"){originalHair=child.gameObject;break;}
        void LoadCatalog(string path,GearCatalog list,bool direct){
            var entries=new List<SelestiaOutfit>();
            var prefabs=Resources.LoadAll<GameObject>(path);

            foreach(var prefab in prefabs) {
                var original=prefab.GetComponent<SelestiaOutfit>();
                if(!original)continue;
                var asset=original.partType==6?Resources.Load<GameObject>("GearActors/"+path+"/"+prefab.name):prefab;
                if(!asset){Debug.LogError("缺少发型预制体 "+prefab.name);continue;}
                var item=Instantiate(asset).GetComponent<SelestiaOutfit>();
                try {item.Bind(target); item.gameObject.AddComponent<GearDye>().Init(item);
                    foreach(var r in item.GetComponentsInChildren<Renderer>(true))
                        GearLabLook.SetSurface(r,r.sharedMaterials,item.partType==6?"Hair":null);
                    item.gameObject.SetActive(false); imports.Add(item); entries.Add(item);}
                catch(System.Exception ex){Debug.LogException(ex);Destroy(item.gameObject);}
            }
            list.Load(entries,direct);
        }
        LoadCatalog("GearImports",catalog,false);
        LoadCatalog("SelekaPack/Clothes",previousCatalog,true);
        catalog.other=previousCatalog;
        previousCatalog.other=catalog;
        coat=player.GetComponentInChildren<CoatController>(true);
        foreach(var cam in player.GetComponentsInChildren<Camera>(true)) cam.enabled=false;
        foreach(var ear in player.GetComponentsInChildren<AudioListener>(true)) ear.enabled=false;
        foreach(var obj in avatar.Costumes) Remember(obj);
        foreach(var obj in avatar.CosplayControllers[2].parts)
            if(obj && obj.name.StartsWith("Selestia_costume_stocking (")) stockingSlots.Add(obj);
        foreach(var c in avatar.CosplayControllers) foreach(var obj in c.parts) Remember(obj);
        font=Font.CreateDynamicFontFromOSFont(new[]{"Microsoft YaHei","SimHei","Arial"},18);
        InitActions();
        ResetLab();
    }
    void Remember(GameObject o) {
        if(!o) return;
        for(var t=o.transform;t && t!=avatar.transform;t=t.parent)
            if(!initial.ContainsKey(t.gameObject)) initial.Add(t.gameObject,t.gameObject.activeSelf);
    }
    public void ResetLab() {
        StopAction();
        if(room!=null)room.Select(0);
        closeUp=false;
        if(PreviewPage){CloseStage();tab=-1;}
        selekaPlayer.Close();
        if(seleka)seleka.Clear();
        foreach(var entry in initial) entry.Key.SetActive(entry.Value);
        owned.Clear();
        foreach(var item in imports) item.gameObject.SetActive(false);
        gear.Restore(new SaveData());
        gear.ExposeExp=5000;
        player.Warp(new Vector3(0,0.03f,0),Quaternion.identity);
        angle=0; tilt=5; distance=3.1f;
        SelectPage(ManakaTab);
    }
    public void Equip(GameObject o,bool on) {
        if(!o) return;
        if(on) {
            owned.Add(o);
            // The preview slots share one skinned mesh. Avoid coincident surfaces.
            if(stockingSlots.Contains(o))
                foreach(var other in stockingSlots) if(other!=o) other.SetActive(false);
            for(var t=o.transform.parent;t && t!=avatar.transform;t=t.parent) t.gameObject.SetActive(true);
        }
        o.SetActive(on);
    }
    public bool Buy(int id) {
        bool ok=gear.ChangeItemNum(id,1);
        status=ok ? "已加入测试背包" : "未能加入";
        return ok;
    }
    public void Pick() {
        if(!gear.Dropped || Busy) return;
        var area=gear.Dropped.GetComponentInChildren<InteractAreaController>(true);
        if(area) area.Interact();
    }
    void Update() {
        Cursor.lockState=CursorLockMode.None; Cursor.visible=true;
        RestoreFaceLayer();
        if(PreviewPage)missions.Advance(Time.deltaTime);
        if(ActionInput())return;
        if(Input.GetKeyDown(KeyCode.Tab)) visible=!visible;
        if(studioLook && Input.GetKeyDown(KeyCode.F8))studioLook.SetCinema(!studioLook.Cinematic);
        if(studioLook && studioLook.Cinematic && Input.GetKeyDown(KeyCode.F9))studioLook.CycleForm();
        if(!visible)player.Locomotion.EditingGearSearch=false;
        if(!player.Locomotion.EditingGearSearch && Input.GetKeyDown(KeyCode.I))visible=true;
        bool over=visible && Input.mousePosition.x<Width;
        player.Locomotion.mouseSensitivity=0;
        if(!over) {
            if(Input.GetMouseButton(1)) {
                angle+=Input.GetAxisRaw("Mouse X")*4;
                tilt=Mathf.Clamp(tilt-Input.GetAxisRaw("Mouse Y")*3,0,60);
            }
            distance=Mathf.Clamp(distance-Input.mouseScrollDelta.y*.22f,1.2f,6f);
        }
        if(player.transform.position.y < -3){
            if(room!=null)room.Select(0);
            else player.Warp(new Vector3(0,.03f,0));
        }
    }
    void OnDestroy(){
        if(actionMenu)Destroy(actionMenu.gameObject);
    }
    void OnDisable(){
        ExitRoom();
        ReleaseActions();
        if(actionMenu){
            if(actionMenu.Open)actionMenu.Toggle();
            actionMenu.gameObject.SetActive(false);
        }
        if(studioLook)studioLook.enabled=false;
        CloseStage();
        tab=-1;
        if(hairHidden && originalHair)originalHair.SetActive(true);
        hairHidden=false;
        if(seleka)seleka.Clear();
    }
    Vector3 FaceTarget(Vector3 fallback){
        if(SourceTab && Wardrobe.TryNativeFocus(out var focus))return focus;
        var actor=PreviewPage && missions.Model ? missions.Model : avatar.Animator;
        if(!actor || !actor.avatar || !actor.avatar.isValid || !actor.isHuman)return fallback;
        var left=actor.GetBoneTransform(HumanBodyBones.LeftEye);
        var right=actor.GetBoneTransform(HumanBodyBones.RightEye);
        if(left && right)return (left.position+right.position)*.5f;
        var head=actor.GetBoneTransform(HumanBodyBones.Head);
        return head ? head.position : fallback;
    }
    void LateUpdate() {
        PlaceInRoom();
        var loco=player.Locomotion;
        bool moving=loco.MoveInput.sqrMagnitude>.0001f || loco.IsCrouching;
        bool walkRequested=!BlockControls && !loco.EditingGearSearch &&
            (Input.GetKey(KeyCode.W)||Input.GetKey(KeyCode.S)||Input.GetKey(KeyCode.A)||Input.GetKey(KeyCode.D));
        if(SourceTab){
            Wardrobe.Follow(moving);
            if(!performance.IsValid())Wardrobe.EnsureStanding(moving);
        }
        if(PreviewPage && missions.Model)missions.FollowPlayer(moving);
        bool walkingFrame=moving || walkRequested || stride>=0;
        AnimateAction(moving || walkRequested);
        if(SourceTab){
            Wardrobe.SyncActor();
            if(tab==ManakaTab)Wardrobe.UpdateActionDynamics(walkingFrame,Time.deltaTime);
            Wardrobe.UpdateFabric(Time.deltaTime);
        }
        UpdateHint();
        selekaPlayer.Equipment.Follow();
        if(originalHair){
            bool replace=false;
            foreach(var item in imports)if(item.partType==6 && item.gameObject.activeSelf){replace=true;break;}
            if(replace && originalHair.activeSelf){originalHair.SetActive(false);hairHidden=true;}
            if(!replace && hairHidden){originalHair.SetActive(true);hairHidden=false;}
        }
        float left=visible ? Width/Screen.width : 0;
        view.rect=new Rect(left,0,1-left,1);
        var center=player.transform.position+Vector3.up*.86f;
        if(usingSpot)center=usingSpot.transform.position+Vector3.up*(usingSpot.bed?.29f:.5f);
        bool portrait=tab==CastTab ? castWardrobe.CastPortrait : closeUp;
        bool film=studioLook && studioLook.Cinematic;
        var focus=film || portrait ? FaceTarget(center) : center;
        if(portrait)center=tab==CastTab ? castWardrobe.CastFocus : focus-Vector3.up*.055f;
        float radius=portrait ? (tab==CastTab ? distance*.26f : Mathf.Max(.42f,distance*.26f)) : distance;
        view.transform.position=center+Quaternion.Euler(-tilt,angle,0)*Vector3.forward*radius;
        view.transform.LookAt(center);
        if(film)studioLook.Frame(center,focus,PreviewPage && missions.Model ? missions.Model : avatar.Animator);
    }
    static readonly string[] tabs={"动作","基础装备","套装","道具","导入","前作 NPC","任务试穿","前作玩家","Roxanne","催眠试穿","本体适配","催眠角色"};
    static readonly string[] basic={"鞋","内裤","裤装","胸衣","比基尼上衣","手套","丝袜","配饰"};
    static readonly string[] goods={"饮用水","道具 01","隐身药","药剂 03","逆转药剂 04","身体彩绘","解除隐身","隐身药 · 可重复","彩绘 · 可重复","清除彩绘"};
    static string ItemName(int id,string key) {
        if(id>=0 && id<goods.Length) return goods[id];
        if(id==10000) return "手铐钥匙";
        if(id==10001) return "遥控器";
        if(id==10002) return "无人机控制器";
        return key;
    }
    bool Button(string s)=>GUILayout.Button(s,GUILayout.MinHeight(32));
    void Row(GameObject o,string title,int price) {
        GUILayout.BeginVertical(GUI.skin.box);
        GUILayout.Label(title+"   ·   "+price+" RP");
        if(!o) GUILayout.Label("无独立模型引用");
        else {
            GUILayout.BeginHorizontal();
            if(Button(owned.Contains(o)?"已购":"测试购买")) owned.Add(o);
            if(Button(o.activeInHierarchy?"卸下":"试穿")) Equip(o,!o.activeInHierarchy);
            GUILayout.EndHorizontal();
        }
        GUILayout.EndVertical();
    }
    void Actions() {
        GUILayout.Label("外套     A "+coat.State+"     B "+coat.SubState);
        GUI.enabled=!Busy && !gear.Dropped;
        if(actionMenu && Button("E   打开动作面板"))actionMenu.Toggle();
        if(Button("解开外套 / 末档放下")) gear.HandleClothing(true,false,false);
        if(Button("Q   副状态前进")) gear.HandleClothing(false,false,true);
        if(Button("Space   收回")) gear.HandleClothing(false,true,false);
        GUI.enabled=!Busy && gear.Dropped;
        if(Button("拾取地上外套")) Pick();
        GUI.enabled=!Busy;
        GUILayout.Space(12);
        GUILayout.Label("售货机与饮水 · 库存 "+gear.Count(0));
        if(Button("购买饮用水 · 播放售货动画")) gear.TryBuyWater();
        GUI.enabled=!Busy && gear.Count(0)>0;
        if(Button("喝水 · 播放使用动画")) gear.TryUseWater();
        GUI.enabled=true;
        GUILayout.Label("待转移水分 "+gear.PendingMoisture.ToString("0.00"));
        GUILayout.Space(10);
        GUILayout.Label("WASD 移动   Shift 跑   C 蹲下\nE 动作面板   F 家具互动\n右键拖动环视   滚轮缩放\nTab 隐藏面板   I 查看道具");
    }
    void Parts() {
        var r=db.MCosplay.Get(series);
        var parts=avatar.CosplayControllers[series].parts;
        GUILayout.BeginHorizontal();
        if(Button("上一组")) {series=(series+20)%21;scroll=Vector2.zero;}
        if(Button("下一组")) {series=(series+1)%21;scroll=Vector2.zero;}
        GUILayout.EndHorizontal();
        GUILayout.Label((r.Type+1)+" / 21   "+Label(r.SeriesNameKey,r.name));
        GUILayout.BeginHorizontal();
        if(Button("整组试穿")) foreach(var o in parts) Equip(o,true);
        if(Button("整组卸下")) foreach(var o in parts) Equip(o,false);
        GUILayout.EndHorizontal();
        for(int i=0;i<parts.Length;i++) Row(parts[i],(i+1)+"  "+Label(r.PartsRecords[i].NameKey,parts[i].name),r.PartsRecords[i].Price);
    }
    void Items() {
        GUILayout.Label("测试购买只加库存。灰色项尚未接通效果。");
        foreach(var r in db.MItem.records) {
            GUILayout.BeginVertical(GUI.skin.box);
            GUILayout.Label(Label(r.NameKey,ItemName(r.Type,r.NameKey))+"   × "+gear.Count(r.Type)+"   ·   "+r.Price+" RP");
            GUILayout.Label("#"+r.Type+"   "+r.name.Replace("MItemRecord",""));
            GUILayout.BeginHorizontal();
            if(Button("购买 +1")) Buy(r.Type);
            GUI.enabled=gear.Count(r.Type)>0;
            if(Button("移除 -1")) gear.ChangeItemNum(r.Type,-1);
            GUI.enabled=r.Type==0 && !Busy && gear.Count(0)>0;
            if(Button(r.Type==0?"使用":"仅库存")) gear.TryUseWater();
            GUI.enabled=true;
            GUILayout.EndHorizontal();
            GUILayout.EndVertical();
        }
    }
    void OnGUI() {
        if(!gear || !visible || (actionMenu && actionMenu.Open)) return;
        var old=GUI.matrix;
        GUI.matrix=Matrix4x4.Scale(new Vector3(Scale,Scale,1));
        var saved=GUI.skin.font;
        GUI.skin.font=font;
        float w=Width/Scale,h=Screen.height/Scale;
        GUI.color=new Color(.07f,.11f,.17f,1);
        GUI.DrawTexture(new Rect(0,0,w,h),Texture2D.whiteTexture);
        GUI.color=Color.white;
        GUILayout.BeginArea(new Rect(14,12,w-28,h-24));
        GUI.contentColor=new Color(.5f,.91f,.88f);
        GUILayout.BeginHorizontal();
        if(studioLook && studioLook.Cinematic){
            if(GUILayout.Button("阴影 "+studioLook.FormLabel+"  F9",GUILayout.Height(26)))studioLook.CycleForm();
        }else GUILayout.Label("装备检查室");
        GUI.contentColor=Color.white;
        if(studioLook && GUILayout.Button(studioLook.Cinematic?"日间模式  F8":"电影模式  F8",GUILayout.Height(26)))
            studioLook.SetCinema(!studioLook.Cinematic);
        if(tab!=CastTab && GUILayout.Button(closeUp?"看全身":"看特写",GUILayout.Height(26)))closeUp=!closeUp;
        GUILayout.EndHorizontal();
        if(studioLook)studioLook.DrawFormLevel();
        if(ShowLegacyPages){
            int next=GUILayout.SelectionGrid(tab,tabs,4,GUILayout.Height(96));
            if(next!=tab)SelectPage(next);
        }else GUILayout.Label(tabs[ManakaTab],GUI.skin.box,GUILayout.Height(30));
        GUILayout.Space(8);
        if(tab==5){
            int section=GUILayout.Toolbar(previousPage,previousTabs,GUILayout.Height(32));
            if(section!=previousPage){previousPage=section;scroll=Vector2.zero;}
        }
        if(tab<0){
            GUILayout.FlexibleSpace();
            if(Button("重新载入本体适配"))SelectPage(ManakaTab);
            GUILayout.FlexibleSpace();
        }else if(tab==MissionsTab){
            missions.Draw(ref scroll,ref status);
            player.Locomotion.EditingGearSearch=missions.EditingSearch;
        }else if(SourceTab){
            Wardrobe.Draw(ref scroll,ref status);
            player.Locomotion.EditingGearSearch=SourceTab && Wardrobe.EditingSearch;
            if(SourceTab && Wardrobe.ChangeActor){
                var savedScroll=scroll;
                SelectPage(tab);
                if(SourceTab)scroll=savedScroll;
            }
        }else if(tab==SelekaPlayerTab){
            if(selekaPlayer.Draw(ref scroll,ref status))SelectPage(SelekaPlayerTab);
        }else{
            scroll=GUILayout.BeginScrollView(scroll);
            if(tab==0) Actions();
            if(tab==1) {
                GUILayout.Label("当前角色使用外套。连帽衫属于其他预制体。");
                foreach(var r in db.MCostume.records) {
                    var obj=avatar.Costumes[r.Type];
                    if(r.Type==6 && !obj) {
                        var leg=db.MCosplay.Get(2);
                        int i=System.Array.FindIndex(leg.PartsRecords,x=>x.name=="RCosplayPartsOriginalStocking");
                        if(i>=0) obj=avatar.CosplayControllers[2].parts[i];
                    }
                    Row(obj,basic[r.Type],r.Price);
                }
            }
            if(tab==2) Parts();
            if(tab==3) Items();
            if(tab==4)catalog.Draw(ref scroll,ref status);
            if(tab==5 && previousPage==0)previousCatalog.Draw(ref scroll,ref status);
            if(tab==5 && previousPage==1 && seleka)seleka.Draw(Busy,ref status);
            GUILayout.EndScrollView();
        }
        GUILayout.Label(!PreviewPage && Busy?"动作进行中   "+gear.ActiveAction:status);
        GUILayout.BeginHorizontal();
        if(Button("转到另一面")) angle+=180;
        GUI.enabled=!Busy;
        if(PreviewPage){
            GUI.enabled=true;
            if(Button(missions.Model?"重置副本":"重新扫描"))SelectPage(tab);
        }else if(ShowLegacyPages && Button("重置检查室")) ResetLab();
        GUI.enabled=true;
        GUILayout.EndHorizontal();
        GUILayout.EndArea();
        GUI.skin.font=saved;
        GUI.matrix=old;
    }
}
