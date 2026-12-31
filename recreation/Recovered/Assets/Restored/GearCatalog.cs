using UnityEngine;
using System;
using System.Collections.Generic;
using System.Linq;

public sealed class GearCatalog {
    static readonly string[] parts={"整套/其他","上装","下装","袜子","手套","鞋履","发型","装饰","内衣"};
    List<SelestiaOutfit> items;
    public IGrouping<string,SelestiaOutfit>[] packs;
    string current,query="";
    int category;
    bool worn;
    static string Pack(SelestiaOutfit x)=>string.IsNullOrWhiteSpace(x.packName)?"未归类的旧导入":x.packName;
    static string Set(SelestiaOutfit x)=>string.IsNullOrWhiteSpace(x.setName)?"独立部件":x.setName;
    static string Name(SelestiaOutfit x)=>string.IsNullOrWhiteSpace(x.partName)?x.label:x.partName;
    static string Heading(string key){
        switch(key.ToLowerInvariant()){
            case "fullbody":return "连体套装 · fullbody";
            case "meka_suit":return "机甲套装 · meka_suit";
            case "gloves":return "手套";
            case "socks":return "袜子";
            default:return key.Replace('_',' ');
        }
    }
    bool direct;
    public GearCatalog other;
    public int ClearWorn(){
        int n=0;
        if(items!=null)foreach(var item in items)if(Active(item)){item.gameObject.SetActive(false);n++;}
        return n;
    }
    public int Wear(SelestiaOutfit item){
        if(!items.Contains(item))throw new ArgumentException("Unknown garment");
        return (other?.ClearWorn()??0)+item.Wear(items);
    }
    public void Load(List<SelestiaOutfit> entries,bool singleSource=false){
        direct=singleSource;
        items=entries;
        packs=entries.OrderBy(Pack).ThenBy(x=>x.partType).ThenBy(Set).ThenBy(Name)
            .GroupBy(Pack).ToArray();
    }
    static bool Active(SelestiaOutfit x)=>x.gameObject.activeSelf;
    static bool Button(string s)=>GUILayout.Button(s,GUILayout.MinHeight(34));
    static void Title(string s){
        var old=GUI.contentColor;GUI.contentColor=new Color(.48f,.92f,.88f);
        GUILayout.Label(s,new GUIStyle(GUI.skin.label){wordWrap=true,fontStyle=FontStyle.Bold});
        GUI.contentColor=old;
    }
    public void Draw(ref Vector2 scroll,ref string status){
        if(items==null || items.Count==0){GUILayout.Label(direct?"未载入前作装备，请检查 SelekaPack/Clothes。":"暂无历史导入服装。");return;}
        var wrap=new GUIStyle(GUI.skin.button){wordWrap=true,alignment=TextAnchor.MiddleLeft,padding=new RectOffset(10,10,8,8)};
        if(direct){
            GUILayout.BeginHorizontal();
            if(Button(worn?"全部前作服装":"查看已穿  "+items.Count(Active))){worn=!worn;scroll=Vector2.zero;}
            if(Button("卸下前作服装")){ClearWorn();status="已卸下前作服装";scroll=Vector2.zero;}
            GUILayout.EndHorizontal();
        }
        if(!direct && current==null && !worn){
            Title("服装包  "+packs.Length+"     部件  "+items.Count);
            if(Button("查看已穿服装  "+items.Count(Active))){worn=true;scroll=Vector2.zero;}
            GUILayout.BeginHorizontal();GUILayout.Label("搜索",GUILayout.Width(46));query=GUILayout.TextField(query);
            if(GUILayout.Button("清空",GUILayout.Width(56)))query="";
            GUILayout.EndHorizontal();
            foreach(var pack in packs){
                if(query!="" && !pack.Any(x=>(pack.Key+" "+Heading(Set(x))+" "+Name(x)).IndexOf(query,StringComparison.OrdinalIgnoreCase)>=0))continue;
                string info=pack.Count()+" 件    已穿 "+pack.Count(Active);
                if(GUILayout.Button(pack.Key+"\n"+info,wrap)){current=pack.Key;category=0;scroll=Vector2.zero;}
                GUILayout.Space(5);
            }
            return;
        }
        if(!direct && Button("‹  返回服装包")){current=null;worn=false;scroll=Vector2.zero;return;}
        if(worn && !items.Any(Active))GUILayout.Label(direct?"还没有穿上前作服装":"还没有穿上导入服装");
        if(!worn){
            int next=GUILayout.SelectionGrid(category,new[]{"全部","上装","下装","袜子","手套","鞋履","发型","装饰","内衣","整套"},5,GUILayout.Height(68));
            if(next!=category){category=next;scroll=Vector2.zero;}
        }
        foreach(var pack in packs){
            if(!direct && !worn && current!=pack.Key)continue;
            var groups=pack.Where(x=>worn?Active(x):category==0||(category==9?0:category)==x.partType).GroupBy(Set).ToArray();
            if(groups.Length==0){if(!worn)GUILayout.Label("本包没有该类服装");continue;}
            Title(pack.Key);
            foreach(var group in groups){
                GUILayout.Space(6);Title(Heading(group.Key));
                var numbers=new Dictionary<string,int>();
                foreach(var item in group){
                    string name=Name(item);
                    numbers.TryGetValue(name,out int n);numbers[name]=++n;
                    string variant=name.EndsWith("_a")?" A":name.EndsWith("_b")?" B":"";
                    string part=parts[Mathf.Clamp(item.partType,0,parts.Length-1)];
                    string caption=part+variant+"   "+name+(n>1?"  ("+n+")":"");
                    if(GUILayout.Button((Active(item)?"卸下   ":"试穿   ")+caption,wrap)){
                        if(Active(item)){item.gameObject.SetActive(false);status="已卸下";}
                        else {int removed=Wear(item);status=removed==0?"已试穿":"自动卸下 "+removed+" 件其他来源或重叠服装";}
                    }
                    if(Active(item))item.GetComponent<GearDye>()?.Draw();
                }
            }
        }
    }
}



