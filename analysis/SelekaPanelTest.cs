using UnityEditor;
using UnityEngine;
using System;
public class SelekaPanelTest:EditorWindow {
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
        var w=CreateInstance<SelekaPanelTest>();
        w.source=new SelekaPlayerSource();
        w.source.Load("Assets/Resources/SelekaPlayerIndex.json");
        try{
            w.position=new Rect(40,40,390,700);
            w.ShowUtility();
            w.SendEvent(new Event{type=EventType.Layout});
            int checks=0;
            for(int j=0;j<4;j++){
                w.Click(48+96*j,207);
                foreach(var r in w.source.Rows){
                    if(r.ring<0)continue;
                    w.Click(195+r.x*340/700,410-r.y*340/700);
                    if(w.source.Controls.Slot(j)!=r)throw new Exception("Mismatch slot "+j+" expected "+r.id+" actual "+w.source.Controls.Slot(j)?.id+" "+w.message);
                    checks++;
                }
            }
            if(checks!=32)throw new Exception("Missing actions");
            Debug.Log("SELEKA PANEL PASS slot clicks="+checks+" events="+w.calls);
        }finally{w.source.Close();w.source=null;w.Close();}
    }
}
