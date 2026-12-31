using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

// Overrides belong to the inspection project. They never touch a game save or a source catalog.
public static class GearRiskRules {
    [Serializable] public struct Rule {
        public string key;
        public int level,side;
        public float near,rate;
        public Rule(string key,int level,int side=0){
            this.key=key;this.level=level;this.side=side;
            near=level==2?3f:1.4f;
            rate=level==2?32f:16f;
        }
        public string Label=>Levels[level]+" · "+Sides[side];
        public Rule WithLevel(int value)=>new Rule(key,value,side);
    }
    [Serializable] public class Options {
        public float angle=120,range=8,scale=1,decay=6,delay=3;
        public float minWait=4,maxWait=12,minSit=10,maxSit=24;
        public void Clamp(){
            angle=Mathf.Clamp(angle,20,180);range=Mathf.Clamp(range,1,20);
            scale=Mathf.Clamp(scale,.1f,5);decay=Mathf.Clamp(decay,0,50);delay=Mathf.Clamp(delay,0,60);
            minWait=Mathf.Clamp(minWait,1,120);maxWait=Mathf.Clamp(maxWait,minWait,120);
            minSit=Mathf.Clamp(minSit,1,120);maxSit=Mathf.Clamp(maxSit,minSit,120);
        }
    }
    public static Options Global {get;private set;}=new Options();
    [Serializable] class Settings {
        public Options options;
        public List<Rule> rules=new List<Rule>();
    }
    public static readonly string[] Levels={"安全","可疑","高危"};
    public static readonly string[] Sides={"任意侧","仅前侧","仅后侧"};
    [Serializable] class Preset {
        public string key;
        public int level,side,layer;
        public float near,rate;
        public bool chest;
    }
    [Serializable] class PresetTable { public Preset[] rules; }
    static readonly Dictionary<string,Preset> presets=new Dictionary<string,Preset>();
    public const string Unclothed="body/unclothed";
    public static bool IsInnerGarment(string source,string id){
        // Some imported inner pieces use the generic accessory slot. Ignore prop masks.
        return presets.TryGetValue(Garment(source,id,false),out var p) && p.layer<0 && p.level==1;
    }
    public static int Layer(string key)=>presets.TryGetValue(key,out var p)?p.layer:0;
    public static bool ChestTarget(string key)=>presets.TryGetValue(key,out var p) && p.chest;
    static void LoadPresets(){
        presets.Clear();
        var asset=Resources.Load<TextAsset>("GearResidentDefaults");
        if(!asset){Debug.LogWarning("缺少丈夫警觉默认表");return;}
        var table=JsonUtility.FromJson<PresetTable>(asset.text);
        foreach(var p in table.rules){
            presets[p.key]=p;
            defaults[p.key]=new Rule(p.key,p.level,p.side){near=p.near,rate=p.rate};
        }
    }
    static readonly Dictionary<string,Rule> saved=new Dictionary<string,Rule>();
    static readonly Dictionary<string,Rule> defaults=new Dictionary<string,Rule>();
    static readonly Dictionary<(string,string),string> keys=new Dictionary<(string,string),string>();
    static string path;
    public static string Message {get;private set;}
    public static string DebugLine {get;set;}
    public static void Init(GearActionMenu.Entry[] entries){
        defaults.Clear();keys.Clear();saved.Clear();Global=new Options();
        foreach(var e in entries){
            if(e.expression)continue;
            var key=Key(e);
            bool skirt=e.source=="Roxanne" && (e.id=="sharedassets1.assets:2999" || e.id=="sharedassets1.assets:3000" ||
                e.id=="sharedassets1.assets:2946" || e.id=="sharedassets1.assets:2947");
            int level=skirt?1:e.intimate?2:e.group==2 && e.key!="pick" && e.key!="close"?1:0;
            defaults[key]=new Rule(key,level,skirt?2:0);
            if(e.group!=4)continue;
            var set=GearActionSet.Find(e.source,e.id);
            if(set==null)continue;
            foreach(var part in set.parts){
                if(part.menu!=e.id)continue;
                if(!string.IsNullOrEmpty(part.id))keys[(e.source,part.id)]=key;
                if(!string.IsNullOrEmpty(part.alias))keys[(e.source,part.alias)]=key;
            }
        }
        defaults["action/drop"]=new Rule("action/drop",2);
        defaults[Unclothed]=new Rule(Unclothed,2){near=3f,rate=64f};
        LoadPresets();
        path=Path.Combine(Path.GetDirectoryName(Application.dataPath),"UserSettings","GearResident.json");
        Message="更改后自动保存";
        if(!File.Exists(path))return;
        try{
            var data=JsonUtility.FromJson<Settings>(File.ReadAllText(path));
            Global=data.options??new Options();
            Global.Clamp();
            foreach(var rule in data.rules)
                if(!string.IsNullOrEmpty(rule.key) && rule.level>=0 && rule.level<3 && rule.side>=0 && rule.side<3 &&
                   rule.near>=0 && rule.near<=8 && rule.rate>=1 && rule.rate<=100)saved[rule.key]=rule;
        }catch(Exception ex){
            Message="配置读取失败，暂停写入";path=null;Debug.LogWarning(ex.Message);
        }
    }
    public static string Motion(string source,string id){
        if(!keys.TryGetValue((source,id),out string key))keys[(source,id)]=key="motion/"+source+"/"+id;
        return key;
    }
    public static string Key(GearActionMenu.Entry e)=>e.group==4?Motion(e.source,e.id):"action/"+e.key;
    static readonly Dictionary<(string,string,bool),string> garments=new Dictionary<(string,string,bool),string>();
    public static string Garment(string source,string id,bool removed){
        var pair=(source,id,removed);
        if(!garments.TryGetValue(pair,out var key))garments[pair]=key=(removed?"removed/":"worn/")+source+"/"+id;
        return key;
    }
    public static Rule Get(string key){
        if(saved.TryGetValue(key,out var r) || defaults.TryGetValue(key,out r))return r;
        return new Rule(key,0);
    }
    public static void Set(string key,Rule value){
        value.key=key;saved[key]=value;
    }
    public static void Reset(string key)=>saved.Remove(key);
    static bool Adjust(string label,ref float value,float step,float min,float max){
        GUILayout.BeginHorizontal();
        GUILayout.Label(label+"   "+value.ToString("0.#"));
        float before=value;
        if(GUILayout.Button("−",GUILayout.Width(44)))value=Mathf.Max(min,value-step);
        if(GUILayout.Button("+",GUILayout.Width(44)))value=Mathf.Min(max,value+step);
        GUILayout.EndHorizontal();
        value=Mathf.Round(value*10)/10;
        return before!=value;
    }
    public static void DrawOptions(){
        var g=Global;
        bool change=Adjust("正面视角（度）",ref g.angle,10,20,180);
        change|=Adjust("视距（米）",ref g.range,1,1,20);
        change|=Adjust("怀疑增长倍率",ref g.scale,.1f,.1f,5);
        change|=Adjust("回落前等待（秒）",ref g.delay,1,0,60);
        change|=Adjust("每秒回落",ref g.decay,1,0,50);
        change|=Adjust("最短站立（秒）",ref g.minWait,1,1,g.maxWait);
        change|=Adjust("最长站立（秒）",ref g.maxWait,1,g.minWait,120);
        change|=Adjust("最短坐下（秒）",ref g.minSit,1,1,g.maxSit);
        change|=Adjust("最长坐下（秒）",ref g.maxSit,1,g.minSit,120);
        if(GUILayout.Button("恢复全局默认值")){Global=new Options();change=true;}
        if(change)Save();
    }
    public static void Save(){
        if(path==null)return;
        try{
            Directory.CreateDirectory(Path.GetDirectoryName(path));
            string tmp=path+".tmp";
            File.WriteAllText(tmp,JsonUtility.ToJson(new Settings{options=Global,rules=new List<Rule>(saved.Values)},true));
            if(File.Exists(path))File.Replace(tmp,path,null);
            else File.Move(tmp,path);
            Message="已保存";
        }catch(Exception ex){Message="保存失败，本次仍生效";Debug.LogWarning(ex.Message);}
    }
}


public sealed partial class SourceWardrobe {
    sealed partial class LocalCloset {
        bool editRisk,editRemoved,globalRisk;
        Vector2 optionsScroll;
        Entry selectedRisk;
        int riskPart;
        static readonly string[] wearStates={"穿着时","脱下后 2 秒"};
        string RiskKey(Entry row,int part=0){
            if(row.item!=null)return GearRiskRules.Garment(row.owner.source,row.item.key,editRemoved);
            if(row.set!=null)return GearRiskRules.Motion(row.set.source,row.set.parts[part].menu);
            if(row.mission!=null)return GearRiskRules.Key(row.mission);
            return GearRiskRules.Motion(row.owner.source,row.clip.id);
        }
        void CopyRisk(Entry row,GearRiskRules.Rule value){
            int count=row.set?.parts.Length??1;
            for(int i=0;i<count;i++)GearRiskRules.Set(RiskKey(row,i),value);
        }
        void DrawRisks(ref Vector2 scroll){
            if(GUILayout.Button(globalRisk?"返回单项配置":"全局设置  ·  视野、怀疑和停留时间")){
                globalRisk=!globalRisk;
            }
            if(globalRisk){
                optionsScroll=GUILayout.BeginScrollView(optionsScroll);
                GearRiskRules.DrawOptions();
                GUILayout.EndScrollView();
                return;
            }
            Filter();
            if(section!=Motion){
                int index=GUILayout.Toolbar(editRemoved?1:0,wearStates,GUILayout.Height(29));
                editRemoved=index==1;
            }
            GUILayout.Label(GearRiskRules.DebugLine);
            DrawPages(ref scroll);
            scroll=GUILayout.BeginScrollView(scroll);
            if(results.Count==0)GUILayout.Label("没有符合筛选条件的项目");
            for(int i=page*PageSize;i<Math.Min(results.Count,(page+1)*PageSize);i++){
                var row=results[i];
                var first=GearRiskRules.Get(RiskKey(row));
                string summary=first.Label;
                if(row.set!=null){
                    for(int j=1;j<row.set.parts.Length;j++){
                        var part=GearRiskRules.Get(RiskKey(row,j));
                        if(part.level!=first.level || part.side!=first.side || part.near!=first.near || part.rate!=first.rate){
                            summary="分段配置";break;
                        }
                    }
                }
                bool selected=selectedRisk==row;
                if(RowButton(row.Name+"\n"+row.owner.source+"  ·  "+summary,selected)){
                    selectedRisk=selected?null:row;riskPart=0;
                }
                if(selected)DrawRule(row);
            }
            GUILayout.EndScrollView();
        }
        void DrawRule(Entry row){
            GUILayout.BeginVertical(GUI.skin.box);
            if(row.set!=null){
                var parts=row.set.parts;
                GUILayout.BeginHorizontal();
                if(GUILayout.Button("前段",GUILayout.Width(60)))riskPart=(riskPart+parts.Length-1)%parts.Length;
                GUILayout.Label((riskPart+1)+"/"+parts.Length+"  "+parts[riskPart].label);
                if(GUILayout.Button("后段",GUILayout.Width(60)))riskPart=(riskPart+1)%parts.Length;
                GUILayout.EndHorizontal();
            }
            var key=RiskKey(row,riskPart);
            var rule=GearRiskRules.Get(key);
            var old=rule;
            int level=GUILayout.Toolbar(rule.level,GearRiskRules.Levels,GUILayout.Height(30));
            if(level!=rule.level)rule=rule.WithLevel(level);
            if(old.level>0){
                rule.side=GUILayout.Toolbar(rule.side,GearRiskRules.Sides,GUILayout.Height(30));
                GUILayout.Label("方向以玩家为准，丈夫必须正看向目标");
                GUILayout.BeginHorizontal();
                GUILayout.Label(rule.near==0?"只增加怀疑":"暴露距离  "+rule.near.ToString("0.0")+" 米");
                if(GUILayout.Button("−",GUILayout.Width(42)))rule.near=Mathf.Max(0,rule.near-.2f);
                if(GUILayout.Button("+",GUILayout.Width(42)))rule.near=Mathf.Min(8,rule.near+.2f);
                GUILayout.EndHorizontal();
                GUILayout.BeginHorizontal();
                GUILayout.Label("每秒怀疑基值  "+rule.rate.ToString("0"));
                if(GUILayout.Button("−",GUILayout.Width(42)))rule.rate=Mathf.Max(1,rule.rate-1);
                if(GUILayout.Button("+",GUILayout.Width(42)))rule.rate=Mathf.Min(100,rule.rate+1);
                GUILayout.EndHorizontal();
            }
            if(!rule.Equals(old)){
                rule.near=Mathf.Round(rule.near*10)/10;
                GearRiskRules.Set(key,rule);GearRiskRules.Save();
            }
            GUILayout.BeginHorizontal();
            if(GUILayout.Button("恢复默认")){GearRiskRules.Reset(key);GearRiskRules.Save();}
            if(row.set!=null && GUILayout.Button("应用到整套")){CopyRisk(row,rule);GearRiskRules.Save();}
            if(GUILayout.Button("应用到本页")){
                for(int i=page*PageSize;i<Math.Min(results.Count,(page+1)*PageSize);i++)CopyRisk(results[i],rule);
                GearRiskRules.Save();
            }
            GUILayout.EndHorizontal();
            GUILayout.EndVertical();
        }
    }
}
