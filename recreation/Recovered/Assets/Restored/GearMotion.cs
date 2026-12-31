using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEngine;
using UnityEngine.Animations;
using UnityEngine.Playables;

// The menu uses slots for Missions, while the player uses asset IDs.
[Serializable] public sealed class GearActionSet {
    [Serializable] public sealed class Part {
        public string id,menu,label,alias;
        public int state;
        public bool speed;
    }
    public string source,title;
    public Part[] parts;
    [Serializable] sealed class Catalog { public GearActionSet[] sets=null; }
    static Dictionary<(string,string),GearActionSet> entries;
    static readonly Dictionary<(string,int),GearActionSet> bindings=new Dictionary<(string,int),GearActionSet>();
    public static GearActionSet Find(string source,string id){
        if(entries==null){
            entries=new Dictionary<(string,string),GearActionSet>();
            try{
                string path=Path.Combine(Application.streamingAssetsPath,"GearMotion","ActionSets.json");
                foreach(var set in JsonUtility.FromJson<Catalog>(File.ReadAllText(path)).sets){
                    foreach(var p in set.parts){
                        // Shared clips keep their first catalog entry, but each state belongs to its own set.
                        if(!entries.ContainsKey((set.source,p.menu)))entries.Add((set.source,p.menu),set);
                        if(p.id!=p.menu)entries.Add((set.source,p.id),set);
                        if(!string.IsNullOrEmpty(p.alias))entries.Add((set.source,p.alias),set);
                        if(p.state>=0)bindings.Add((set.source,p.state),set);
                    }
                }
            }catch(Exception e){
                entries.Clear();bindings.Clear();
                Debug.LogWarning("动作套表读取失败，保留单项 · "+e.Message);
            }
        }
        entries.TryGetValue((source,id),out var result);
        return result;
    }
    public static GearActionSet At(string source,int index){
        bindings.TryGetValue((source,index),out var set);
        return set;
    }
}

// One manual clock on the isolated mannequin. Only catalog IDs can be requested by a route.
// No donor animator, behaviours, gameplay parameters or animation events run on the player.
public sealed partial class MissionsPreview {
#pragma warning disable 0649
    [Serializable] sealed class Route {
        public int to;
        public bool auto,seconds;
        public float exitTime,fade,offset;
        public string condition;
    }
    [Serializable] sealed class MotionState {
        public string id,clip,name,controller,origin,group,parameter;
        public int layer,index;
        public float rate,offset;
        public bool loop,mirror,configured;
        public Route[] edges;
        public bool SameState(MotionState other)=>origin==other.origin && layer==other.layer && index==other.index;
    }
    [Serializable] sealed class MotionTable {
        public string source;
        public MotionState[] states;
    }
#pragma warning restore 0649
    readonly Dictionary<string,MotionTable> motionTables=new Dictionary<string,MotionTable>();
    MotionTable table;
    MotionState state;
    Action<string> selectMotion;
    Func<string,AnimationClip> blendLoader;
    Route automatic;
    Route requested;
    float requestedExit;
    bool useStates=true,paused,showRoutes,finishGarment;
    float elapsed,tempo=1,phaseOffset;
    AnimationMixerPlayable mixer;
    AnimationClipPlayable outgoing,partner;
    float fadeDuration,fadeAge,partnerWeight,partnerLength;
    float outgoingStart,outgoingSpan,outgoingTime,outgoingRate;
    bool outgoingLoop;
    Vector2 routeScroll;
    string motionError;
    GearActionSet activeSet;
    GearActionSet.Part activePart;
    bool showOtherRoutes;
    public bool InSet(GearActionSet set)=>set!=null && activeSet==set;
    public void OpenSet(GearActionSet set){
        if(InSet(set)){showRoutes=true;routeScroll=Vector2.zero;}
    }
    public bool HasMotionState=>state!=null;
    public string FacialSource=>table?.source;
    public string FacialAction=>state?.id;
    public int FacialState {get;private set;}
    public int FacialRevision {get;private set;}
    public float FacialTime {get;private set;}
    public float FacialBlend=>UsingStates?partnerWeight:0;
    public string ExpressionStatus {get;set;}
    void ResetFaceClock(float time){
        FacialTime=time;
        FacialRevision++;
    }
    public bool UsingStates=>state!=null && useStates;
    public bool GarmentComplete=>state!=null && elapsed>=1;
    float Span=>(rangeEnd>rangeStart?rangeEnd:current.length)-rangeStart;
    float Rate=>UsingStates?state.rate:1;
    bool Wrap=>UsingStates?state.loop && !finishGarment:repeat;

    MotionTable ReadMotionTable(string source){
        if(motionTables.TryGetValue(source,out var data))return data;
        try{
            string path=Path.Combine(Application.streamingAssetsPath,"GearMotion",source+".json");
            data=JsonUtility.FromJson<MotionTable>(File.ReadAllText(path));
            if(data==null || data.source!=source || data.states==null ||
               data.states.Any(s=>s==null || string.IsNullOrEmpty(s.id) || s.edges==null ||
                   s.edges.Any(e=>e.to<0 || e.to>=data.states.Length)))
                throw new InvalidDataException("动画状态表不完整");
        }catch(Exception e){
            Debug.LogWarning(source+" · 使用单段播放 · "+e.Message);
            data=null;
        }
        motionTables[source]=data;
        return data;
    }
    void ClearMotion(){
        requested=null;
        activeSet=null;activePart=null;showOtherRoutes=false;
        table=null;state=null;automatic=null;selectMotion=null;blendLoader=null;
        elapsed=phaseOffset=fadeDuration=fadeAge=partnerWeight=partnerLength=0;
        paused=showRoutes=finishGarment=false;
        mixer=default;outgoing=partner=default;
        motionError=null;
    }
    public void BindMotion(string source,string id,Action<string> select,bool garment=false,Func<string,AnimationClip> load=null){
        if(!current || !graph.IsValid() || switchItem!=null)return;
        var data=ReadMotionTable(source);
        if(data==null)return;
        // First entries have player priority over the optional preview controllers.
        var match=data.states.FirstOrDefault(x=>x.id==id && !x.mirror) ?? data.states.FirstOrDefault(x=>x.id==id);
        if(match==null)return;
        var preferred=GearActionSet.Find(source,id)?.parts.FirstOrDefault(p=>p.id==id);
        if(preferred!=null && ValidPart(data,preferred))match=data.states[preferred.state];
        table=data;selectMotion=select;blendLoader=load;finishGarment=garment;
        EnterState(match,0);
    }
    void EnterState(MotionState next,float offset){
        requested=null;
        state=next;elapsed=0;phaseOffset=offset;
        int index=Array.IndexOf(table.states,next);
        FacialState=index;
        ResetFaceClock(0);
        activeSet=GearActionSet.At(table.source,index);
        if(activeSet!=null && !activeSet.parts.All(p=>ValidPart(table,p)))activeSet=null;
        activePart=activeSet?.parts.First(p=>p.state==index);
        automatic=finishGarment?null:state.edges.FirstOrDefault(e=>e.auto);
        SampleMotion();
    }
    static bool ValidPart(MotionTable data,GearActionSet.Part p)=>
        p.state>=0 && p.state<data.states.Length && data.states[p.state].id==p.id;
    public void SelectSetPart(GearActionSet set,GearActionSet.Part part){
        if(table==null || set.source!=table.source || !ValidPart(table,part))return;
        if(state.id==part.id && activePart!=part)EnterState(table.states[part.state],0);
    }
    // The player chooses the branch. Only the controller supplies its exit and fade.
    public bool RequestPart(GearActionSet set,GearActionSet.Part part){
        if(!InSet(set) || finishGarment || part==null || part==activePart)return false;
        var target=table.states[part.state];
        var edge=UsingStates?state.edges.FirstOrDefault(e=>e.to==part.state):null;
        if(edge!=null && edge.exitTime>0 && !paused && Span>0 && Rate!=0){
            float exit=edge.exitTime;
            if(Wrap && exit<1 && elapsed>=exit)exit+=Mathf.Floor(elapsed-exit)+1;
            if(exit>elapsed){
                requested=edge;requestedExit=exit;
                return true;
            }
        }
        SwitchMotion(target,edge,SyncSpeed(part,edge));
        return true;
    }
    bool SyncSpeed(GearActionSet.Part part,Route edge)=>activePart.speed && part.speed &&
        Rate>0 && table.states[part.state].rate>0 && (edge==null || edge.offset==0);
    void BindMission(string id)=>BindMotion("Missions",id,SelectMission);
    void SelectMission(string id){
        var info=extra.FirstOrDefault(c=>c.id==id);
        if(info!=null && PlayExtra(info))return;
        var target=table.states.First(x=>x.id==id);
        if(extras.Contains(target.clip) && Play(target.clip)){MissionSelection=target.clip;return;}
        throw new InvalidOperationException("请从穿脱页选择配套衣物");
    }
    void EnsureMixer(){
        if(mixer.IsValid())return;
        mixer=AnimationMixerPlayable.Create(graph,3);
        graph.Connect(motion,0,mixer,0);
        mixer.SetInputWeight(0,1);
        graph.GetOutput(0).SetSourcePlayable(mixer);
    }
    AnimationClipPlayable AddInput(AnimationClip clip,int slot){
        EnsureMixer();
        var input=AnimationClipPlayable.Create(graph,clip);
        input.SetApplyFootIK(false);
        graph.Connect(input,0,mixer,slot);
        return input;
    }
    void SampleMotion(){
        if(!current || state==null || !graph.IsValid())return;
        float progress=elapsed;
        if(UsingStates){
            float shift=Mathf.Repeat(state.offset+phaseOffset,1f);
            progress=Rate<0?(shift>0?shift:1)-elapsed:shift+elapsed;
        }
        float phase=Wrap?Mathf.Repeat(progress,1):Mathf.Clamp01(progress);
        float time=rangeStart+Mathf.Min(phase*Span,Mathf.Max(0,Span-.0001f));
        motion.SetTime(time);
        if(mixer.IsValid()){
            float w=fadeDuration>0?Mathf.Clamp01(fadeAge/fadeDuration):1;
            if(outgoing.IsValid() && w<1){
                float t=outgoingTime+fadeAge*outgoingRate;
                if(outgoingLoop && outgoingSpan>0)t=Mathf.Repeat(t,outgoingSpan);
                outgoing.SetTime(outgoingStart+Mathf.Clamp(t,0,Mathf.Max(0,outgoingSpan-.0001f)));
            }
            if(partner.IsValid())partner.SetTime(Mathf.Min(phase*partnerLength,Mathf.Max(0,partnerLength-.0001f)));
            mixer.SetInputWeight(0,w*(1-partnerWeight));
            mixer.SetInputWeight(1,1-w);
            mixer.SetInputWeight(2,w*partnerWeight);
        }
        graph.Evaluate(0);
        UpdateHand(time);
    }
    void AdvanceMotion(float delta){
        if(paused)return;
        float step=delta*tempo;
        FacialTime+=step;
        fadeAge+=step;
        float length=Mathf.Lerp(Span,partnerLength,partnerWeight);
        if(length>0)elapsed+=step*Mathf.Abs(Rate)/length;
        SampleMotion();
        if(requested!=null){
            if(elapsed>=requestedExit){
                var part=activeSet.parts.First(p=>p.state==requested.to);
                SwitchMotion(table.states[requested.to],requested,SyncSpeed(part,requested));
            }
        }else if(UsingStates && automatic!=null && elapsed>=automatic.exitTime && fadeAge>=fadeDuration)
            SwitchMotion(table.states[automatic.to],automatic);
    }
    void SwitchMotion(MotionState target,Route route=null,bool sync=false){
        // Re-enter via the owning wardrobe so equipment, face curves and hand keys are rebuilt.
        var old=current;
        float priorFaceTime=FacialTime;
        float oldTime=SourceTime,oldStart=rangeStart,oldSpan=Span,oldRate=Rate;
        bool oldLoop=Wrap;
        bool expanded=showRoutes,hold=paused;
        var scroll=routeScroll;
        float phase=sync && oldSpan>0?Mathf.Repeat((oldTime-oldStart)/oldSpan,1):0;
        float fade=route==null ? .12f : route.fade*(route.seconds?1:Span/Mathf.Max(.001f,Mathf.Abs(Rate)));
        var owner=table;
        try{
            selectMotion(target.id);
            if(table!=owner || state==null || state.id!=target.id)throw new InvalidOperationException("目标动作不可用");
            EnterState(target,route?.offset??0);
            showRoutes=expanded;routeScroll=scroll;
            if(sync){
                elapsed=Mathf.Repeat(phase-(UsingStates?target.offset:0),1);
                FacialTime=phase*Span;
                paused=hold;handIndex=0;SampleMotion();
                if(hold)fade=0;
            }
            // Roxanne's blink and breath routines span emote changes.
            if(table.source=="Roxanne")FacialTime=priorFaceTime;
            if(fade>0 && old){
                outgoing=AddInput(old,1);
                outgoingStart=oldStart;outgoingTime=oldTime-oldStart;outgoingSpan=oldSpan;
                outgoingRate=oldRate;outgoingLoop=oldLoop;
                fadeDuration=fade;
                SampleMotion();
            }
        }catch(Exception e){
            requested=null;
            automatic=null;
            motionError="切换失败 · "+e.Message;
            Debug.LogWarning(motionError);
        }
    }
    public void DrawStateMode(){
        if(!HasMotionState)return;
        if(GUILayout.Button(useStates?"状态机":"单段",GUILayout.Width(65),GUILayout.Height(31))){
            useStates=!useStates;
            seekDynamics=true;
            // Restore the selected leaf, without retaining any mixer weight or exit progress.
            partnerWeight=0;fadeAge=fadeDuration;paused=false;handIndex=0;
            EnterState(state,0);
        }
    }
    public void DrawMotionBar(){
        if(!string.IsNullOrEmpty(motionError))GUILayout.Label(motionError);
        if(!HasMotionState)return;
        GUILayout.BeginHorizontal();
        if(GUILayout.Button(paused?"继续":"暂停",GUILayout.Width(56),GUILayout.Height(28)))paused=!paused;
        if(GUILayout.Button("重播",GUILayout.Width(52),GUILayout.Height(28))){
            ResetFaceClock(0);
            seekDynamics=true;
            requested=null;
            elapsed=0;fadeAge=fadeDuration;paused=false;handIndex=0;SampleMotion();
        }
        GUILayout.Label((tempo*Rate).ToString("0.##")+"×",GUILayout.Width(51));
        tempo=GUILayout.HorizontalSlider(tempo,.25f,2f);
        if(GUILayout.Button("原速",GUILayout.Width(50),GUILayout.Height(28)))tempo=1;
        if(GUILayout.Button(showRoutes?"收起 ▴":activeSet!=null?"套内 ▾":"状态 ▾",GUILayout.Width(70),GUILayout.Height(28))){
            showRoutes=!showRoutes;routeScroll=Vector2.zero;
        }
        GUILayout.EndHorizontal();
        string suffix=UsingStates && automatic!=null?"  →  "+table.states[automatic.to].name:Wrap?" · 循环":"";
        if(requested!=null){
            suffix="";
            string pending=activeSet.parts.First(p=>p.state==requested.to).label;
            if(GUILayout.Button("等待切换 · "+pending+"  "+requestedExit.ToString("0.##")+" 周期  × 取消"))requested=null;
        }
        string caption=activeSet==null?state.name:activeSet.title+" · "+activePart.label;
        GUILayout.Label(caption+"   "+(SourceTime-rangeStart).ToString("0.0")+" / "+Span.ToString("0.0")+" s"+suffix);
    }
    void DrawBlend(MotionState other){
        if(blendLoader==null || !UsingStates)return;
        GUILayout.Label("混合强度 · "+state.clip+" → "+other.clip);
        float weight=GUILayout.HorizontalSlider(partnerWeight,0,1);
        if(Mathf.Approximately(weight,partnerWeight))return;
        try{
            if(!partner.IsValid()){
                var clip=blendLoader(other.id);
                if(!clip || !clip.humanMotion)throw new InvalidDataException(other.clip);
                partner=AddInput(clip,2);partnerLength=clip.length;
            }
            partnerWeight=weight;SampleMotion();
        }catch(Exception e){motionError="混合不可用 · "+e.Message;blendLoader=null;}
    }
    // Render in place of the long catalog, keeping the transport and stop buttons reachable.
    public bool DrawRoutes(){
        if(!showRoutes || state==null)return false;
        routeScroll=GUILayout.BeginScrollView(routeScroll);
        GearActionSet.Part picked=null;
        if(activeSet!=null && !finishGarment){
            GUILayout.Label(activeSet.title+" · 选择阶段或速度");
            for(int i=0;i<activeSet.parts.Length;i++){
                if(i%3==0)GUILayout.BeginHorizontal();
                var p=activeSet.parts[i];
                if(GUILayout.Button((p==activePart?"▶ ":"")+p.label,GUILayout.MinHeight(31)))picked=p;
                if(i%3==2 || i==activeSet.parts.Length-1)GUILayout.EndHorizontal();
            }
        }
        GUILayout.Label(state.controller+" · "+state.origin+" · 层 "+state.layer+" / 状态 "+state.index);
        GUILayout.Label(state.clip+(state.mirror?" · 预览未镜像":""));
        if(!string.IsNullOrEmpty(ExpressionStatus))GUILayout.Label("表情 · "+ExpressionStatus);
        if(Span>0 && !finishGarment){
            GUILayout.Label(Rate==0?"定格姿势 · 拖动查看片段":"拖动定位并暂停");
            float position=Wrap?Mathf.Repeat(elapsed,1):Mathf.Clamp01(elapsed);
            float frame=GUILayout.HorizontalSlider(position,0,1);
            if(!Mathf.Approximately(frame,position)){
                seekDynamics=true;
                requested=null;
                elapsed=Wrap?Mathf.Floor(elapsed)+Mathf.Min(frame,.9999f):frame;
                FacialTime=elapsed*Span;
                fadeAge=fadeDuration;paused=true;SampleMotion();
            }
        }
        if(!string.IsNullOrEmpty(state.parameter))GUILayout.Label("速度参数 "+state.parameter+" · 由倍率滑杆控制");
        MotionState next=null;
        Route chosen=null;
        if(table.source=="HypnoWorker" && state.name.EndsWith("_Piston",StringComparison.Ordinal)){
            var other=table.states.FirstOrDefault(x=>x!=state && x.SameState(state));
            if(other!=null)DrawBlend(other);
        }
        if(finishGarment)GUILayout.Label("衣物联动中 · 完成后同步穿戴状态");
        else if(UsingStates && activeSet!=null && !showOtherRoutes){
            if(GUILayout.Button("查看控制器的其他分支 ▾"))showOtherRoutes=true;
        }else if(UsingStates){
            if(activeSet!=null && GUILayout.Button("收起其他分支 ▴"))showOtherRoutes=false;
            bool found=false;
            foreach(var edge in state.edges){
                found=true;
                var target=table.states[edge.to];
                if(activeSet!=null && activeSet.parts.Any(p=>p.state==edge.to))continue;
                string label=edge==automatic?"自动 · "+edge.exitTime.ToString("0.##"):"手动 · "+edge.condition;
                if(GUILayout.Button(label+"\n"+target.name+" · "+target.clip,GUILayout.MinHeight(34))){
                    next=target;chosen=edge;
                }
            }
            foreach(var s in table.states){
                if(s==state)continue;
                string label;
                if(activeSet!=null && (s.group==state.group && !string.IsNullOrEmpty(s.group) ||
                    activeSet.parts.Any(p=>table.states[p.state]==s)))continue;
                if(s.id==state.id)label=s.controller+" · 层 "+s.layer;
                else if(!string.IsNullOrEmpty(state.group) && s.group==state.group)label="同组";
                else if(!state.configured && s.SameState(state))label="同一混合树";
                else continue;
                found=true;
                if(GUILayout.Button(label+" · "+s.name+"\n"+s.clip,GUILayout.MinHeight(34)))next=s;
            }
            if(!found && activeSet==null)GUILayout.Label(state.configured?"按来源配置独立播放":"当前状态没有可直接切换的分支");
        }else GUILayout.Label("单段播放中。点「单段」恢复状态机。");
        GUILayout.EndScrollView();
        if(picked!=null && picked!=activePart){
            RequestPart(activeSet,picked);
        }else if(next!=null)SwitchMotion(next,chosen);
        return true;
    }
}
