using UnityEngine;
using System;

public sealed class GearDye : MonoBehaviour {
    [Serializable] class Style {
        public Color[] colors;
        public Vector4 gloss,metal;
    }
    static readonly string[] dyes={"_Color","_DyeR","_DyeG","_DyeB"};
    static readonly string[] regions={"底色","分区一","分区二","分区三"};
    Material source,live;
    string key;
    int region;
    bool open;
    string notice="";
    public void Init(SelestiaOutfit item){
        var r=item.GetComponent<SkinnedMeshRenderer>();
        source=r.sharedMaterial;
        if(!source || source.shader.name!="Recovered/HS2 Fabric")return;
        key="GearLab.Fabric."+Hash128.Compute(item.label+":"+item.garmentMesh.vertexCount).ToString();
        live=new Material(source);
        r.sharedMaterial=live;
        if(!PlayerPrefs.HasKey(key))return;
        try{
            var style=JsonUtility.FromJson<Style>(PlayerPrefs.GetString(key));
            if(style?.colors?.Length!=4)return;
            for(int i=0;i<4;i++)live.SetColor(dyes[i],style.colors[i]);
            live.SetVector("_Metal",style.metal);live.SetVector("_Gloss",style.gloss);
        }catch(Exception){notice="无法读取配色，已使用默认值";}
    }
    void OnDestroy(){if(live)Destroy(live);}
    static float Slider(string label,float value){
        GUILayout.BeginHorizontal();
        GUILayout.Label(label,GUILayout.Width(66));
        float result=GUILayout.HorizontalSlider(value,0,1);
        GUILayout.EndHorizontal();
        return result;
    }
    public void Draw(){
        if(!live)return;
        if(GUILayout.Button(open?"收起调色":"配色与光泽",GUILayout.MinHeight(28)))open=!open;
        if(!open)return;
        var preview=live.GetTexture("_Preview");
        if(preview){
            GUILayout.Label("原包预览 · 当前配色为估算");
            GUILayout.Label(preview,GUILayout.Width(140),GUILayout.Height(140));
        }
        if(live.GetTexture("_Mask"))region=GUILayout.Toolbar(region,regions);
        string id=dyes[region];
        var c=live.GetColor(id);
        c.r=Slider("红",c.r);c.g=Slider("绿",c.g);c.b=Slider("蓝",c.b);
        live.SetColor(id,c);
        var metal=live.GetVector("_Metal");var gloss=live.GetVector("_Gloss");
        metal[region]=Slider("金属度",metal[region]);gloss[region]=Slider("光泽",gloss[region]);
        live.SetVector("_Metal",metal);live.SetVector("_Gloss",gloss);
        GUILayout.BeginHorizontal();
        if(GUILayout.Button("保存配色")){
            var style=new Style{colors=Array.ConvertAll(dyes,s=>live.GetColor(s)),metal=metal,gloss=gloss};
            PlayerPrefs.SetString(key,JsonUtility.ToJson(style));notice="已保存本件配色";
        }
        if(GUILayout.Button("恢复默认")){
            live.CopyPropertiesFromMaterial(source);PlayerPrefs.DeleteKey(key);notice="已恢复默认";
        }
        GUILayout.EndHorizontal();
        if(notice!="")GUILayout.Label(notice);
    }
}
