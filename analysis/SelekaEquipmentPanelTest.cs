using UnityEditor;
using UnityEngine;
using System;
using System.Linq;
public class SelekaEquipmentPanelTest:EditorWindow {
    SelekaPlayerSource source;
    Vector2 scroll;
    string message="";
    int calls;
    void OnGUI(){
        if(source==null)return;
        calls++;
        GUILayout.BeginArea(new Rect(0,0,390,700));
        source.Draw(ref scroll,ref message);
        GUILayout.EndArea();
    }
    void Click(float x,float y){
        foreach(var type in new[]{EventType.MouseDown,EventType.MouseUp}){
            SendEvent(new Event{type=type,mousePosition=new Vector2(x,y),button=0});
        }
    }
    public static void Run(){
        var w=CreateInstance<SelekaEquipmentPanelTest>();
        w.source=new SelekaPlayerSource();
        var actor=Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>("Assets/SelekaTestRig.prefab")).GetComponent<Animator>();
        try{
            if(!w.source.Load("PlayerAdapterOutput/standalone.bundle")||!w.source.AttachCurrent(actor))
                throw new Exception("Missing test bundle");
            var items=w.source.Equipment.Items;
            w.position=new Rect(40,40,390,700);
            w.ShowUtility();
            w.SendEvent(new Event{type=EventType.Layout});
            int checks=0;
            foreach(var group in new[]{"内衣","随身道具","服装配饰","鞋袜","放置道具"}){
                int i=checks++;
                w.Click(60+i%3*128,52+i/3*31);
                var list=items.Where(x=>x.group==group).ToArray();
                var valid=list.First(p=>p.display||p.row.id==20||p.row.id==17||p.row.id==-1||p.row.id==38);
                int row=Array.IndexOf(list,valid);
                w.Click(80,155+row*36);
                if(!valid.Active)throw new Exception("Panel failed "+group+" row="+row+" message="+w.message+" active="+string.Join(",",items.Where(x=>x.Active).Select(x=>x.label)));
            }
            w.Click(314,83);
            if(items.Count(p=>p.Active)!=5)throw new Exception("active count");
            w.Click(80,155);
            if(items.Count(p=>p.Active)!=4)throw new Exception("single remove");
            w.Click(70,120);
            if(items.Any(p=>p.Active))throw new Exception("clear all");
            Debug.Log("SELEKA EQUIPMENT PANEL PASS groups="+checks+" active tab, single remove, remove all, events="+w.calls);
        }finally{w.source.Close();w.source=null;w.Close();DestroyImmediate(actor.gameObject);}
    }
}
