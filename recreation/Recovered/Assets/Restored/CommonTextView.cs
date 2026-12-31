using UnityEngine;
using System.Collections.Generic;
using TMPro;
namespace Common.CommonUI {
public class CommonTextView:MonoBehaviour {
    [SerializeField] string key;
    [SerializeField] bool isListenChangeEvent,isNoChangeFont;
    [SerializeField] int fontMaterialId;
    static Dictionary<string,string[]> rows;
    public static int Language {get; private set;}=0;
    public static void SetLanguage(int language){
        Language=language;
        foreach(var view in FindObjectsOfType<CommonTextView>(true))if(view.isListenChangeEvent)view.Refresh();
    }
    public static string Translate(string id,string fallback){
        if(rows==null){
            rows=new Dictionary<string,string[]>();
            var table=Resources.Load<TextAsset>("dictionary");
            if(table)foreach(var line in table.text.Split('\n')){
                var parts=line.TrimEnd('\r').Split('\t');
                if(parts.Length>=5)rows[parts[1]]=parts;
            }
        }
        return !string.IsNullOrEmpty(id)&&rows.TryGetValue(id,out var row)&&row.Length>Language+2&&!string.IsNullOrEmpty(row[Language+2])?row[Language+2]:fallback;
    }
    public bool IsSkipSetText{get;set;}
    void Start(){if(!IsSkipSetText)Refresh();}
    void Refresh(){
        if(!TryGetComponent<TMP_Text>(out var label))return;
        var fonts=ExposureUnnoticed2.Object3D.IngameManager.AssetReferencer.Catalog;
        if(!isNoChangeFont){
            var selected=Language switch{
                2=>fonts.fontSc,3=>fonts.fontTc,4=>fonts.fontKr,7=>fonts.fontTh,
                5 or 6 or 8 or 9=>fonts.fontGL,_=>fonts.defaultFont
            };
            if(selected)label.font=selected;
        }
        if(string.IsNullOrEmpty(key))return;
        if(fontMaterialId!=0&&Language<fonts.fontMaterials.Length)label.fontSharedMaterial=fonts.fontMaterials[Language];
        label.text=Translate(key,label.text);
    }
}
}


