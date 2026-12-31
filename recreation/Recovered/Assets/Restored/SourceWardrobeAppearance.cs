using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

// Source materials and fitted geometry live beside the original catalogs. Only preview meshes are modified.
public sealed partial class SourceWardrobe {
#pragma warning disable 0649
    [Serializable] class Param { public string key; public float[] value; }
    [Serializable] class Basis { public string id; public int n; public long native,player,fit; }
#pragma warning restore 0649
    readonly bool playerOnly;
    Shader toon;
    float shine=1f;
    Clip standing;
    bool idleFailed;
    string ReviewFile(string file)=>Path.Combine(PathOf("Appearance"),file);
    [Serializable] class Panel { public string id; public int n; public long offset,end; }
    [Serializable] class PanelMap { public Panel[] parts; public float[] baseline; }
    class ClothChannel {
        public SkinnedMeshRenderer skin;
        public int input,plus,minus;
        public float rest;
    }
    readonly HashSet<string> followParts=new HashSet<string>();
    static readonly string[] shapeInputs={"Breast_big","Basis.001","Foot_hill"};
    float[] panelRest;

    void RefreshBodyChannels(Outfit obj){
        if(!body)return;
        foreach(var ch in obj.channels){
            if(!ch.skin)continue;
            float d=body.GetBlendShapeWeight(ch.input)-ch.rest;
            ch.skin.SetBlendShapeWeight(ch.plus,Mathf.Max(0f,d));
            ch.skin.SetBlendShapeWeight(ch.minus,Mathf.Max(0f,-d));
        }
    }
    void OpenAppearance(){
        if(playerOnly){
            var map=JsonUtility.FromJson<PanelMap>(File.ReadAllText(ReviewFile("follow.json")));
            panelRest=map.baseline;
            foreach(var p in map.parts)followParts.Add(p.id);
        }
        toon=shader;
        var id=source=="Roxanne"?"sharedassets1.assets:2808":source=="NTRMaster"?"sharedassets0.assets:548":"sharedassets0.assets:106";
        standing=source=="LoveRoom"?null:catalog.animations.FirstOrDefault(x=>x.id==id);
        idleFailed=false;
    }
    void CloseAppearance(){
        clothGloss.Clear();followParts.Clear();panelRest=null;toon=null;standing=null;
    }
    void HighlightControl(){
        if(!toon || !toon.isSupported){
            GUILayout.Label("当前使用兼容材质");
            return;
        }
        GUILayout.BeginHorizontal();
        GUILayout.Label("衣料反光 "+Mathf.RoundToInt(100*shine)+"%",GUILayout.Width(126));
        float strength=GUILayout.HorizontalSlider(shine,0,1);
        if(GUILayout.Button("原值",GUILayout.Width(55)))strength=1;
        if(Mathf.Abs(shine-strength)>.0001f){
            if(local==null)SetShine(strength);
            else foreach(var owner in local.Sources)owner.SetShine(strength);
        }
        GUILayout.EndHorizontal();
    }
    void SetShine(float strength){
        shine=strength;
        foreach(var pair in mats){
            if(clothGloss.TryGetValue(pair.Key,out float gloss))pair.Value.SetFloat("_Smoothness",gloss*shine);
        }
    }
    void StartHuman(Clip clip,bool repeat){
        if(!bundles.TryGetValue(clip.file,out var pack)){
            pack=AssetBundle.LoadFromFile(PathOf(clip.file));
            if(!pack)throw new InvalidDataException("无法读取 "+clip.file);
            bundles.Add(clip.file,pack);
        }
        var anim=pack.LoadAsset<AnimationClip>(clip.path);
        if(!stage.PlayHuman(anim))throw new InvalidDataException("非人形片段 "+clip.name);
        if(clip.finish>clip.begin)stage.SetSourceRange(clip.begin,clip.finish);
        stage.SetSourceLoop(repeat);
    }
    public void EnsureStanding(bool moving){
        if(moving || idleFailed || standing==null || stage==null || stage.IsPlaying)return;
        // Let a face or local equipment track run over the source standing pose.
        if(playing!=null && expression<0 && string.IsNullOrEmpty(playing.part))return;
        try{StartHuman(standing,true);}
        catch(Exception e){idleFailed=true;Debug.LogException(e);}
    }
}
