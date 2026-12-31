using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

// Runtime-only Manaka preview. No edits to the live player, imported meshes or rig.
public sealed partial class SourceWardrobe {
    static readonly string[] figurePages={"衣柜","道具","动作","已穿","外形"};
    static readonly string[] figureTabs={"胸型","体毛","体型"};
    static readonly string[] figureLabels={"胸部大小","身高","大腿","臀部","胯宽","腰围","腹部","上臂"};
    static readonly string[] groomLabels={"原款","01","02","03","04","05","06","07","08"};
    bool HasFigure => playerOnly && source=="HypnoWorker";
    readonly float[] dimensions=new float[8];
    int figureTab;
    bool figureDirty;
    Vector3 restScale;
    Mesh originalFigure,previewFigure;
    GameObject groomRoot;
    SkinnedMeshRenderer groomSkin;
    Material groomMat;
    int groomIndex=-1;
    float density,groomHue,groomSat,groomValue;
    Color groomBase;
    static float Rise(float x,float a,float b){
        float f=Mathf.Clamp01((x-a)/(b-a));return f*f*(3-2*f);
    }
    static float Zone(float z,float a,float b,float c,float d)=>Rise(z,a,b)*Rise(z,d,c);
    // Both clothing and skin are in the same bind space (Z up, -Y forward).
    // The seven control regions follow the source labels. Gains are target-specific.
    static Vector3 FigureDelta(Vector3 p,float[] f){
        float u=Mathf.Abs(p.x),z=p.z,side=Mathf.Sign(p.x);
        float torso=Rise(u,.167f,.107f);
        float chest=f[0]*Zone(z,.865f,.932f,1.004f,1.081f)*Rise(p.y,-.029f,-.096f)*Rise(u,.134f,.085f);
        float thigh=f[2]*Zone(z,.33f,.47f,.593f,.711f)*Rise(u,.204f,.14f);
        float seat=f[3]*Zone(z,.56f,.665f,.739f,.833f)*Rise(p.y,-.012f,.055f)*torso;
        float hip=f[4]*Zone(z,.535f,.676f,.759f,.865f)*Rise(u,.20f,.146f);
        float waist=f[5]*Zone(z,.722f,.81f,.865f,.94f)*torso;
        float belly=f[6]*Zone(z,.714f,.776f,.84f,.918f)*Rise(p.y,-.025f,-.081f)*torso;
        float arm=f[7]*Zone(u,.117f,.165f,.234f,.31f)*Zone(z,.876f,.963f,1.103f,1.166f);
        float center=1.047f-(u-.155f)*.28f;
        return new Vector3(
            p.x*(.092f*hip+.098f*waist)+.11f*(p.x-side*.069f)*thigh*Rise(u,.002f,.026f)+p.x*.069f*chest,
            -.017f*chest+.014f*seat-.011f*belly+(p.y+.035f)*.103f*waist+(p.y+.009f)*.1f*thigh+p.y*.083f*arm,
            (z-.966f)*.17f*chest+(z-center)*.081f*arm);
    }
    float[] CaptureFigureWeights(){
        var saved=new float[body.sharedMesh.blendShapeCount];
        for(int i=0;i<saved.Length;i++)saved[i]=body.GetBlendShapeWeight(i);
        return saved;
    }
    void SetFigureMesh(Mesh mesh){
        var saved=CaptureFigureWeights();body.sharedMesh=mesh;
        for(int i=0;i<Math.Min(saved.Length,mesh.blendShapeCount);i++)body.SetBlendShapeWeight(i,saved[i]);
    }
    void EnsureFigure(){
        if(previewFigure)return;
        var template=Resources.Load<Mesh>("GearActors/Figure");
        var src=body.sharedMesh;
        if(!template || src.vertexCount!=template.vertexCount ||
           src.blendShapeCount>=template.blendShapeCount || src.bindposes.Length!=template.bindposes.Length)
            throw new InvalidDataException("外形副本与当前角色不匹配");
        for(int i=0;i<src.blendShapeCount;i++)
            if(src.GetBlendShapeName(i)!=template.GetBlendShapeName(i))throw new InvalidDataException("外形通道不匹配");
        originalFigure=src;
        previewFigure=template;
        SetFigureMesh(previewFigure);
    }
    void OpenFigure(){
        if(!HasFigure)return;
        restScale=stage.Model.transform.localScale;
        figureTab=0;figureDirty=false;groomIndex=-1;
        Array.Clear(dimensions,0,dimensions.Length);
    }
    void FitFigure(Outfit item){
        if(!HasFigure || item.item.floor || item.item.slot=="Hair" ||
            item.item.slot=="Effect" || item.item.slot=="HandL" || item.item.slot=="HandR")return;
        foreach(var node in item.nodes.Values)if(node is SkinnedMeshRenderer skin)ApplyDimensions(skin);
    }
    void ApplyDimensions(SkinnedMeshRenderer skin){

            for(int i=0;i<dimensions.Length;i++){
                if(i==1)continue;
                int plus=skin.sharedMesh.GetBlendShapeIndex("Figure+"+i);
                if(plus<0)continue;
                float weight=100f*dimensions[i];
                skin.SetBlendShapeWeight(plus,Mathf.Max(0f,weight));
                skin.SetBlendShapeWeight(plus+1,Mathf.Max(0f,-weight));
            }
    }
    void SyncFigure(){
        if(!HasFigure || stage==null || !stage.Model)return;
        if(dimensions[1]!=0)stage.Model.transform.localScale=restScale*(1f+.085f*dimensions[1]);
        if(!figureDirty)return;
        figureDirty=false;
        stage.Model.transform.localScale=restScale*(1f+.085f*dimensions[1]);
        if(previewFigure){
            ApplyDimensions(body);
            if(local!=null){
                foreach(var owner in local.Sources)
                    foreach(var o in owner.worn.Values)FitFigure(o);
            }else foreach(var o in worn.Values)FitFigure(o);
        }
        UpdateGroom();
    }
    void CloseFigure(){
        if(!HasFigure)return;
        if(stage!=null && stage.Model && restScale.sqrMagnitude>0)stage.Model.transform.localScale=restScale;
        if(body && originalFigure && body.sharedMesh==previewFigure)SetFigureMesh(originalFigure);
        previewFigure=originalFigure=null;
        ClearGroom();figureDirty=false;
    }
    void ClearGroom(){
        if(groomRoot){groomRoot.SetActive(false);Dispose(groomRoot);}
        if(groomMat)Dispose(groomMat);
        groomRoot=null;groomSkin=null;groomMat=null;groomIndex=-1;
    }
    void LoadGroom(int style){
        var template=Resources.Load<GameObject>("GearActors/Groom/"+style);
        if(!template || template.activeSelf)throw new InvalidDataException("缺少外形预制体 "+style);
        bool first=groomIndex<0;
        ClearGroom();
        try{
            groomRoot=UnityEngine.Object.Instantiate(template,body.transform,false);
            groomSkin=groomRoot.GetComponent<SkinnedMeshRenderer>();
            groomSkin.bones=joints;groomSkin.rootBone=body.rootBone;
            groomSkin.localBounds=body.localBounds;
            groomMat=UnityEngine.Object.Instantiate(groomSkin.sharedMaterial);
            groomSkin.sharedMaterial=groomMat;
            groomBase=groomMat.color;
            if(first){Color.RGBToHSV(groomBase,out groomHue,out groomSat,out groomValue);density=0;}
            groomIndex=style;
            UpdateGroom();
            groomRoot.SetActive(true);
        }catch{ClearGroom();throw;}
    }
    void UpdateGroom(){
        if(!groomSkin)return;
        groomSkin.SetBlendShapeWeight(0,100f*Mathf.Max(0,-density));
        groomSkin.SetBlendShapeWeight(1,100f*Mathf.Max(0,density));
        ApplyDimensions(groomSkin);
        groomMat.color=Color.HSVToRGB(groomHue,groomSat,groomValue);
    }
    static float FigureSlider(string title,float value,float minimum=-1f){
        GUILayout.BeginHorizontal();
        GUILayout.Label(title,GUILayout.Width(86));
        float next=GUILayout.HorizontalSlider(value,minimum,1f);
        GUILayout.Label(Mathf.RoundToInt(next*100f).ToString(),GUILayout.Width(50));
        GUILayout.EndHorizontal();
        return next;
    }
    void DrawFigure(ref Vector2 scroll,ref string status){
        var tab=GUILayout.Toolbar(figureTab,figureTabs,GUILayout.Height(33));
        if(tab!=figureTab){figureTab=tab;scroll=Vector2.zero;}
        scroll=GUILayout.BeginScrollView(scroll);
        if(figureTab==1){
            if(Button(groomIndex<0?"显示体毛":"关闭体毛")){
                if(groomIndex<0)status=Run(()=>LoadGroom(0),"已加载原款");
                else ClearGroom();
            }
            if(groomIndex>=0){
                int next=GUILayout.SelectionGrid(groomIndex,groomLabels,3,GUILayout.Height(96));
                if(next!=groomIndex)status=Run(()=>LoadGroom(next),"已切换样式");
                if(groomIndex>=0){
                    float d=FigureSlider("浓淡",density);
                    if(d!=density){density=d;figureDirty=true;}
                    groomHue=FigureSlider("色相",groomHue,0);
                    groomSat=FigureSlider("饱和度",groomSat,0);
                    groomValue=FigureSlider("明度",groomValue,0);
                    groomMat.color=Color.HSVToRGB(groomHue,groomSat,groomValue);
                    if(Button("恢复原款")){ClearGroom();status=Run(()=>LoadGroom(0),"已恢复原款");}
                }
            }
        }else{
            GUILayout.Label("0 为原始值 · 仅试穿副本");
            for(int i=figureTab==0?0:1;i<(figureTab==0?1:dimensions.Length);i++){
                float next=FigureSlider(figureLabels[i],dimensions[i]);
                if(next==dimensions[i])continue;
                try{
                    if(i!=1)EnsureFigure();
                    dimensions[i]=next;figureDirty=true;
                }catch(Exception ex){status=ex.Message;}
            }
            if(Button("重置本页")){
                if(figureTab==0)dimensions[0]=0;else Array.Clear(dimensions,1,7);
                figureDirty=true;
            }
        }
        if(Button("重置全部外形")){
            Array.Clear(dimensions,0,dimensions.Length);ClearGroom();figureDirty=true;
        }
        GUILayout.EndScrollView();
    }
}

