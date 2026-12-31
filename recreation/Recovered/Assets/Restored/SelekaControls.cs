using UnityEngine;
using System;
using System.Linq;
using System.Collections.Generic;
using Row=SelekaPlayerSource.Row;

// State isolated to GearLab. Values correspond to player-input-code.csv and player-wheel-layout.csv.
public sealed class SelekaControls {
    readonly HashSet<Row> active=new HashSet<Row>();
    readonly Row[] slots=new Row[4];
    readonly Texture2D[] art=new Texture2D[8];
    readonly Row[] wheel;
    int selected;
    public Row Focus{get;private set;}
    public Row Slot(int i)=>slots[i];
    public bool Active(Row r)=>active.Contains(r);
    public int ShoeIndex{get;private set;}=-1;
    public int StockingMaterial{get;private set;}=-1;
    public int HairIndex{get;private set;}=-1;
    public int Coat{get;private set;}
    public bool HasRing=>wheel.Length==8 && art.All(t=>t);
    public SelekaControls(Row[] rows){
        wheel=rows.Where(r=>r.category=="动作"&&r.ring>=0).OrderBy(r=>r.ring).ToArray();
        for(int i=0;i<8;i++)art[i]=Resources.Load<Texture2D>("SelekaRing/Ring"+i);
    }
    public static int Pose(int action)=>action==0?0:action>=100?action-100:-1;
    public static int NextCoat(int current)=>current==1?3:current==3?6:0;
    public void Choose(Row r){
        Focus=r;
        if(r.category=="动作"){
            if(r.kind=="Coat"&&r.id!=5)Coat=r.id;
            return;
        }
        if(r.category=="鞋类"||r.category=="袜类"||r.category=="发型"){
            active.RemoveWhere(t=>t.category==r.category);
            active.Add(r);
            if(r.category=="鞋类")ShoeIndex=r.id==38?1:r.id==39?0:-1;
            if(r.category=="袜类")StockingMaterial=r.id-101;
            if(r.category=="发型")HairIndex=r.id;
        }else if(!active.Add(r))active.Remove(r);
    }
    public void Assign(int slot,int sector){
        if(slot<0||slot>=slots.Length||sector<0||sector>=wheel.Length)throw new ArgumentOutOfRangeException();
        slots[slot]=wheel[sector];selected=slot;Choose(wheel[sector]);
    }
    public void Clear(){
        active.Clear();Array.Clear(slots,0,slots.Length);
        ShoeIndex=StockingMaterial=HairIndex=-1;selected=Coat=0;Focus=null;
    }
    public static int Hit(float x,float y){
        float d=x*x+y*y;
        if(d<.22f*.22f||d>1)return -1;
        return Mathf.FloorToInt(Mathf.Repeat(Mathf.Atan2(x,-y)*Mathf.Rad2Deg,360f)/45f)%8;
    }
    public string Detail(Row r){
        switch(r.category){
            case "发型":return "发型节点  "+r.id;
            case "鞋类":return r.id==8?"光脚 · 关闭两组鞋":"鞋节点  "+(r.id==38?1:0);
            case "袜类":return r.id==100?"隐藏袜子":"袜子材质  "+(r.id-101);
            case "通用装备":return "配件节点  "+r.id;
            case "身体彩绘":return "彩绘 ID  "+r.id;
            case "动作":
                if(r.kind=="Coat")return r.id==5?"外套后摆 · 独立操作":"外套 · "+r.action;
                if(r.kind=="Interact")return "场景互动 · "+r.action;
                return (r.kind=="Move"?"移动":"普通")+"动作   Pose "+Pose(r.id)+"   ·   TransPose";
            default:return "";
        }
    }
    static string Short(Row row){
        switch(row.id){
            case 101:return "自慰";
            case 102:return "双剪刀手";
            case 103:return "螃蟹步";
            case 104:return "四足步行";
            case 105:return "摇臀";
            case 106:return "蟹腿四足";
            case 107:return "放置道具";
            case 108:return "口交姿势";
            default:return row.label;
        }
    }
    public void DrawWheel(ref string status){
        if(!HasRing){GUILayout.Label("缺少动作轮盘贴图或配置");return;}
        GUILayout.Label("选择快捷槽，再点轮盘分配动作");
        GUILayout.BeginHorizontal();
        for(int i=0;i<4;i++){
            var old=GUI.backgroundColor;
            if(selected==i)GUI.backgroundColor=new Color(.21f,.9f,.82f);
            if(GUILayout.Button((i+1)+"\n"+(slots[i]==null?"空":Short(slots[i])),GUILayout.Height(52))){
                selected=i;if(slots[i]!=null)Choose(slots[i]);
            }
            GUI.backgroundColor=old;
        }
        GUILayout.EndHorizontal();
        Rect box=GUILayoutUtility.GetRect(1,340,GUILayout.ExpandWidth(true));
        float size=Mathf.Min(box.width,box.height);
        size=Mathf.Max(2,size);
        var area=new Rect(box.center.x-size*.5f,box.center.y-size*.5f,size,size);
        var e=Event.current;
        Vector2 d=(e.mousePosition-area.center)*2/size;
        int hit=Hit(d.x,d.y);
        if(GUI.Button(area,GUIContent.none,GUIStyle.none)&&hit>=0){
            Assign(selected,hit);
            status="快捷槽 "+(selected+1)+" · "+Focus.label;

        }
        if(e.type==EventType.Repaint){
            var style=new GUIStyle(GUI.skin.label){alignment=TextAnchor.MiddleCenter,fontSize=Mathf.Clamp((int)(size*.044f),11,16)};
            var old=GUI.color;
            for(int i=0;i<8;i++){
                GUI.color=hit==i?new Color(.24f,.51f,.61f):slots[selected]==wheel[i]?new Color(.09f,.5f,.45f):new Color(.16f,.27f,.38f);
                GUI.DrawTexture(area,art[i]);
            }
            GUI.color=old;
            for(int i=0;i<8;i++){
                var r=wheel[i];
                float x=area.center.x+r.x*size/700f,y=area.center.y-r.y*size/700f;
                GUI.Label(new Rect(x-size*.16f,y-18,size*.32f,36),Short(r),style);
            }
            GUI.Label(new Rect(area.center.x-42,area.center.y-18,84,36),"槽 "+(selected+1),style);
        }
        if(GUILayout.Button("清空当前快捷槽",GUILayout.Height(28)))slots[selected]=null;
        if(Focus!=null&&Focus.category=="动作")GUILayout.Label(Focus.label+"   "+Detail(Focus));
    }
    public void DrawEntry(Row row){
        bool on=row.category=="动作"?Focus==row:Active(row);
        string caption=(on?"●  ":"")+row.label+"   #"+row.id;
        if(GUILayout.Button(caption,GUILayout.MinHeight(34)))Choose(row);
        if(Focus!=row)return;
        GUILayout.Label(Detail(row));
        if(row.category!="动作"){
            GUILayout.Label("原价 "+row.price+"    "+row.name);
            if(!string.IsNullOrEmpty(row.effect))GUILayout.Label(row.effect);
        }
        GUILayout.Label(row.source);
    }
    public void Summary(){
        GUILayout.Label("选择记录 · 共 "+active.Count+" 项");
        if(GUILayout.Button("清空装备选择和快捷槽",GUILayout.Height(32)))Clear();
        foreach(var row in active.OrderBy(x=>x.category).ThenBy(x=>x.id).ToArray())
            GUILayout.Label(row.category+" · "+row.label+"   #"+row.id);
        for(int i=0;i<slots.Length;i++)GUILayout.Label("槽 "+(i+1)+"    "+(slots[i]==null?"空":slots[i].label));
    }
}
