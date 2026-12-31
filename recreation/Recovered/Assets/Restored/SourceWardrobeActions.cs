using System.Collections.Generic;
using System.Linq;
using UnityEngine;

// Use the open wardrobe's bundle owner. Unity cannot open the same bundle twice.
public sealed partial class SourceWardrobe {
    public void StopSelection(){
        local?.StopOthers(this);
        Stop();
    }
    public SkinnedMeshRenderer MenuFace=>face;
    public bool CollectVisibleOutfit(List<string> actions,HashSet<(string,string)> clothes){
        if(local==null)return CollectResidentEvidence(actions,clothes);
        bool dressed=false;
        foreach(var owner in local.Sources)dressed|=owner.CollectResidentEvidence(actions,clothes);
        return dressed;
    }
    bool CollectResidentEvidence(List<string> actions,HashSet<(string,string)> clothes){
        bool dressed=false;
        if(playing!=null && !playing.faceOnly && (!playing.manual || manualWeight>0))actions.Add(GearRiskRules.Motion(source,playing.id));
        foreach(var outfit in worn.Values){
            foreach(var node in outfit.nodes){
                var r=node.Value;
                if(!r || !r.enabled || r.forceRenderingOff || !r.gameObject.activeInHierarchy)continue;
                clothes.Add((source,outfit.item.key));
                var visible=outfit.item;
                if(outfit.item.slot=="Set" && pieces.TryGetValue(node.Key,out var piece)){
                    clothes.Add((source,piece.key));
                    visible=piece;
                }
                // A set can still have visible shoes or trim after the clothing is hidden.
                if(OuterLayer(visible.slot) || visible.slot=="Bra" || visible.slot=="Underwear" ||
                    (visible.slot=="Accessory" && GearRiskRules.IsInnerGarment(source,visible.key)))
                    dressed=true;
            }
        }
        return dressed;
    }
    public bool PlayingEntry(string id)=>playing!=null && playing.id==id;
    public bool PlayMenuAction(string id){
        var clip=catalog?.animations?.FirstOrDefault(c=>!c.hidden && c.id==id);
        if(clip==null)return false;
        if(source=="NTRMaster" && clip.part=="n4798" && clip.name.StartsWith("HandBat_") &&
            clip.name!="HandBat_Walk" && clip.name!="HandBat_Run")
            BatState(clip.name.Substring("HandBat_".Length));
        else Play(clip);
        return true;
    }
    public SourceWardrobe MotionOwner(string target){
        return source==target?this:local?.Sources.FirstOrDefault(x=>x.source==target);
    }
    public AnimationClip ActionClip(string file,string path){
        if(!bundles.TryGetValue(file,out var pack)){
            pack=AssetBundle.LoadFromFile(PathOf(file));
            if(!pack)return null;
            bundles.Add(file,pack);
        }
        return pack.LoadAsset<AnimationClip>(path);
    }
    public bool CanSwitch(string name){
        var owner=MotionOwner("Roxanne");
        if(owner==null || owner.states==null)return false;
        string idle=name.StartsWith("Towel_")?"Towel_Idle":"Jack_Idle";
        var opened=owner.catalog.items.First(x=>x.idle==idle);
        var item=name.EndsWith("_Open")?owner.stateBase[opened.key]:opened;
        return owner.worn.ContainsKey(item.key) && owner.worn[item.key].nodes.Values.Any(n=>!n.forceRenderingOff);
    }
    public void SwitchGarment(string name){
        var owner=MotionOwner("Roxanne");
        if(CanSwitch(name))owner.Play(owner.catalog.animations.First(a=>a.name==name));
    }
    public bool HasOuter=>local!=null?local.Sources.Any(x=>x.HasOwnOuter):HasOwnOuter;
    bool HasOwnOuter=>worn.Values.Any(x=>x.item.parts.Any(outerParts.Contains));
    public bool OuterHidden=>local!=null?local.OuterHidden:hideOuter;
    public void ShowOuter(bool visible){
        if(local!=null)local.OuterHidden=!visible;
        else hideOuter=!visible;
        Sweep();
    }
}
