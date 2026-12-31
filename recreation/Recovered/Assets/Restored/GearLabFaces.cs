using System;
using System.IO;
using System.Text;
using System.Collections.Generic;
using UnityEngine;

public partial class GearLab {
    sealed class FaceTrack {
        public int index;
        public float previous;
        public float[] keys,partner;
        public float Sample(float[] values,float time){
            if(values==null)return previous;
            float f=Mathf.Clamp(time*30f,0,values.Length-1);
            int k=(int)f;
            return Mathf.Lerp(values[k],values[Math.Min(k+1,values.Length-1)],f-k);
        }
    }
    sealed class FaceLayer {
        public readonly List<FaceTrack> channels=new List<FaceTrack>();
        public SkinnedMeshRenderer target;
        public Mesh mesh;
        public SourceWardrobe owner;
        public string action;
        public float elapsed,duration;
        bool applied;

        public void Restore(){
            if(applied && target && target.sharedMesh==mesh)
                foreach(var c in channels)target.SetBlendShapeWeight(c.index,c.previous);
            applied=false;
        }
        public bool mission;
        public bool Valid=>target && target.sharedMesh==mesh;
        public void Pair(FaceLayer other){
            if(other==null || other.target!=target)return;
            foreach(var track in other.channels){
                var match=channels.Find(c=>c.index==track.index);
                if(match==null){match=new FaceTrack{index=track.index};channels.Add(match);}
                match.partner=track.keys;
            }
        }
        public void Apply(float time,float weight=1,float blend=0){
            foreach(var c in channels){
                c.previous=target.GetBlendShapeWeight(c.index);
                float value=c.Sample(c.keys,time);
                if(blend>0)value=Mathf.Lerp(value,c.Sample(c.partner,time),blend);
                target.SetBlendShapeWeight(c.index,Mathf.Lerp(c.previous,value,weight));
            }
            applied=true;
        }
    }
    FaceLayer autoFace,selectedFace;
    GearActionMenu.Entry manualExpression;
    void RestoreFaceLayer(){
        selectedFace?.Restore();
        routedFace?.Restore();
        breathFace?.Restore();
        autoFace?.Restore();
    }
    void ClearFaceLayer(){
        RestoreFaceLayer();
        autoFace=selectedFace=null;
        manualExpression=null;
        ResetRoutedFace();
    }
    SkinnedMeshRenderer TargetFace(){
        if(SourceTab && Wardrobe.MenuFace)return Wardrobe.MenuFace;
        if(!VisibleActor)return null;
        foreach(var r in VisibleActor.GetComponentsInChildren<SkinnedMeshRenderer>(true)){
            var mesh=r.sharedMesh;
            if(mesh && !r.forceRenderingOff && r.enabled && (mesh.GetBlendShapeIndex("eye_close")>=0 ||
                mesh.GetBlendShapeIndex("まばたき")>=0 || mesh.GetBlendShapeIndex("mouth_smile")>=0))return r;
        }
        return null;
    }
    void SetFaceLayer(GearActionMenu.Entry e,bool manual){
        if(e.faceAt<0){selectedFace?.Restore();selectedFace=null;manualExpression=null;return;}
        var layer=ReadFaceLayer(e);
        if(manual){selectedFace?.Restore();selectedFace=layer;manualExpression=e;}
        else autoFace=layer;
    }
    FaceLayer ReadFaceLayer(GearActionMenu.Entry e){
        var faceTarget=TargetFace();
        if(!faceTarget)throw new InvalidDataException("当前角色没有可匹配的面部网格");
        var faceMesh=faceTarget.sharedMesh;
        var layer=new FaceLayer{target=faceTarget,mesh=faceMesh,duration=e.duration};
        // Seek only the selected track. No per-frame JSON reads or channel searches.
        using(var r=new BinaryReader(File.OpenRead(Path.Combine(Application.streamingAssetsPath,"GearMotion","MenuFaces.bytes")))){
            r.BaseStream.Position=e.faceAt;
            int count=r.ReadInt32();
            for(int i=0;i<count;i++){
                string key=Encoding.UTF8.GetString(r.ReadBytes(r.ReadInt32()));
                int index=faceMesh.GetBlendShapeIndex(key);
                int size=r.ReadInt32();
                if(index<0){r.BaseStream.Seek(size*4L,SeekOrigin.Current);continue;}
                var samples=new float[size];
                Buffer.BlockCopy(r.ReadBytes(size*4),0,samples,0,size*4);
                layer.channels.Add(new FaceTrack{index=index,keys=samples});
            }
        }
        if(layer.channels.Count==0)throw new InvalidDataException("当前角色没有同名表情通道");
        return layer;
    }
    void MatchExpression(GearActionMenu.Entry e,bool native){
        // The state observer handles both catalog entry points and internal transitions.
        if(native && missions.HasMotionState)return;
        var provider=native && SourceTab?Wardrobe.MotionOwner(e.source):null;
        // The source wardrobe already samples its embedded curves on the source timeline.
        if(e.group==4 && e.faceAt>=0 && provider!=null)return;
        var track=e.group==4 && e.faceAt>=0?e:actionMenu.Suggest(e);
        if(track==null)return;
        try{
            SetFaceLayer(track,false);
            autoFace.owner=provider;autoFace.action=e.id;
            autoFace.mission=native && e.source=="Missions";
        }catch(Exception ex){
            ClearFaceLayer();
            Debug.LogWarning("动作保留，表情未匹配 · "+ex.Message);
        }
    }
    void ApplyFaceLayer(){
        if(actionMenu && SourceTab && missions.HasMotionState){
            autoFace=null;
            ApplyRoutedFace();
        }else if(faceRevision!=-1)ResetRoutedFace();
        if(autoFace!=null){
            bool active=autoFace.mission?missions.MissionSelection==autoFace.action:autoFace.owner!=null?autoFace.owner.PlayingEntry(autoFace.action):
                performance.IsValid() && stride<0;
            if(!autoFace.Valid || !active)autoFace=null;
            else autoFace.Apply(autoFace.mission || autoFace.owner!=null?missions.SourceTime:clipStart+elapsed);
        }
        if(selectedFace==null)return;
        if(missions.HasMotionState)missions.ExpressionStatus="手动覆盖";
        if(!selectedFace.Valid){selectedFace=null;manualExpression=null;return;}
        selectedFace.Apply(selectedFace.elapsed);
        if(!missions.MotionHeld)selectedFace.elapsed+=Time.deltaTime;
        if(selectedFace.duration>0)selectedFace.elapsed%=selectedFace.duration;
    }

#pragma warning disable 0649
    [Serializable] sealed class FaceRule {
        public string source,id,origin,track,partner;
        public int state,pool;
        public bool loop,phase;
        public float rate;
    }
    [Serializable] sealed class FacePool {public int group;public string[] tracks;}
    [Serializable] sealed class FaceManifest {public FaceRule[] routes;public FacePool[] pools;}
#pragma warning restore 0649
    readonly Dictionary<(string,int),FaceRule> faceRules=new Dictionary<(string,int),FaceRule>();
    readonly Dictionary<int,string[]> facePools=new Dictionary<int,string[]>();
    readonly Dictionary<(string,string),GearActionMenu.Entry> faceEntries=new Dictionary<(string,string),GearActionMenu.Entry>();
    GearActionMenu indexedMenu;
    FaceRule faceRule;
    FaceLayer routedFace,breathFace;
    int faceRevision=-1;
    System.Random faceRandom;
    float faceWindow,windowStart,windowOffset,breathStart,nextBreath,lastFaceClock;
    string poolTrack;
    void ResetRoutedFace(){
        routedFace=breathFace=null;faceRule=null;faceRevision=-1;
        poolTrack=null;faceWindow=windowStart=windowOffset=lastFaceClock=0;
    }
    void IndexFaceRules(){
        if(indexedMenu==actionMenu)return;
        indexedMenu=actionMenu;
        faceEntries.Clear();faceRules.Clear();facePools.Clear();
        foreach(var e in actionMenu.entries)
            if(e.group==4)faceEntries[(e.source,e.id)]=e;
        try{
            string file=Path.Combine(Application.streamingAssetsPath,"GearMotion","FaceRoutes.json");
            var data=JsonUtility.FromJson<FaceManifest>(File.ReadAllText(file));
            foreach(var p in data.pools)facePools.Add(p.group,p.tracks);
            foreach(var r in data.routes)faceRules.Add((r.source,r.state),r);
        }catch(Exception ex){
            faceRules.Clear();facePools.Clear();
            Debug.LogWarning("表情映射不可用，保留片段自带曲线 · "+ex.Message);
        }
    }
    FaceLayer LoadTrack(string source,string id){
        if(string.IsNullOrEmpty(id) || !faceEntries.TryGetValue((source,id),out var e) ||
           !e.expression || e.faceAt<0)return null;
        try{return ReadFaceLayer(e);}
        catch(Exception ex){Debug.LogWarning(source+" 表情不可用 · "+id+" · "+ex.Message);return null;}
    }
    float FaceRange(float low,float high)=>Mathf.Lerp(low,high,(float)faceRandom.NextDouble());
    void NextFaceWindow(float start){
        if(!facePools.TryGetValue(faceRule.pool,out var tracks) || tracks.Length==0){
            faceWindow=float.PositiveInfinity;return;
        }
        if(poolTrack==null || faceRandom.NextDouble()>=.5){
            string next=tracks[faceRandom.Next(tracks.Length)];
            if(next!=poolTrack)routedFace=LoadTrack(faceRule.origin,next);
            poolTrack=next;
        }
        windowStart=start;
        windowOffset=FaceRange(0,Mathf.Max(0,(routedFace?.duration??0)-1));
        faceWindow=start+FaceRange(15,30);
    }
    void BindRoutedFace(){
        IndexFaceRules();
        ResetRoutedFace();
        faceRevision=missions.FacialRevision;
        string source=missions.FacialSource,id=missions.FacialAction;
        // Use a private sequence so neither playback nor seeking touches Unity's game RNG.
        faceRandom=new System.Random(source=="Roxanne"?173:173+missions.FacialState);
        if(faceRules.TryGetValue((source,missions.FacialState),out var rule) && rule.id==id){
            faceRule=rule;
            if(rule.pool>0)NextFaceWindow(0);
            else routedFace=LoadTrack(rule.origin,rule.track);
            if(!string.IsNullOrEmpty(rule.partner))routedFace?.Pair(LoadTrack(rule.origin,rule.partner));
            if(source=="Roxanne"){
                breathFace=LoadTrack(source,"sharedassets1.assets:2812");
                breathStart=routedFace?.duration??0;
                nextBreath=FaceRange(13,17);
            }
            return;
        }
        // An embedded track is sampled by SourceWardrobe at the exact clip time.
        // Keep the old preview suggestion only when no source rule was identified.
        if(source=="Missions")id=missions.MissionSelection;
        if(string.IsNullOrEmpty(id) || !faceEntries.TryGetValue((source,id),out var action) ||
           action.expression || action.faceAt>=0)return;
        var fallback=actionMenu.Suggest(action);
        if(fallback!=null)routedFace=LoadTrack(fallback.source,fallback.id);
    }
    void ApplyRoutedFace(){
        float time=missions.FacialTime;
        if(faceRevision!=missions.FacialRevision || time<lastFaceClock)BindRoutedFace();
        lastFaceClock=time;
        missions.ExpressionStatus=faceRule!=null ?
            faceRule.pool>0?"原姿势组轮换":
            faceRule.phase?"阶段建议":
            faceRule.source=="HypnoWorker" || faceRule.source=="Missions"?"来源提示 · 近似适配":
            faceRule.source=="Roxanne"?"眨眼与呼吸":
            faceRule.source=="LoveHotel"?"原表情层待机":"原控制器条件联动":
            routedFace!=null?"预览建议":
            faceEntries.TryGetValue((missions.FacialSource,missions.FacialAction),out var body) &&
            body.faceAt>=0?"动作自带曲线":"角色默认";
        if(faceRule!=null && faceRule.source=="Roxanne"){
            while(time>=nextBreath){
                breathStart=nextBreath;
                nextBreath+=FaceRange(13,17);
            }
            float breath=time-breathStart,blink=Mathf.Repeat(time,5f);
            if(breathFace!=null && breathFace.Valid && breath>=0 && breath<breathFace.duration)
                breathFace.Apply(breath,Mathf.Min(breath,breathFace.duration-breath)/.25f);
            if(routedFace!=null && routedFace.Valid && blink<routedFace.duration)
                routedFace.Apply(blink,Mathf.Min(blink,routedFace.duration-blink)/.25f);
            return;
        }
        if(faceRule!=null && faceRule.pool>0){
            while(time>=faceWindow)NextFaceWindow(faceWindow);
            time=time-windowStart+windowOffset;
        }
        if(routedFace==null || !routedFace.Valid)return;
        time*=faceRule?.rate??1;
        if(faceRule!=null && faceRule.loop && routedFace.duration>0)time=Mathf.Repeat(time,routedFace.duration);
        float weight=faceRule!=null && faceRule.pool>0?
            Mathf.Min(lastFaceClock-windowStart,faceWindow-lastFaceClock)/.35f:1f;
        routedFace.Apply(time,weight,string.IsNullOrEmpty(faceRule?.partner)?0:missions.FacialBlend);
    }
}
