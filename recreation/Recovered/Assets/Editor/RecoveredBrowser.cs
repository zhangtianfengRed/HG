using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

public sealed class RecoveredBrowser : EditorWindow {
    string[] names={"场景","关卡表","预制体","动画","材质","纹理","全部文件"};
    string[] filters={"t:Scene","t:DefaultAsset","t:Prefab","t:AnimationClip","t:Material","t:Texture",""};
    int tab;
    string query="";
    Vector2 scroll;
    string[] paths=Array.Empty<string>();
    Dictionary<string,string> scenes=new Dictionary<string,string>();
    Dictionary<string,string> stages=new Dictionary<string,string>();
    string master;
    [MenuItem("Tools/恢复内容浏览器")]
    public static void ShowBrowser(){
        var w=GetWindow<RecoveredBrowser>("恢复内容");
        w.minSize=new Vector2(500,310);w.Show();
    }
    void OnEnable(){Index();}
    void Index(){
        var all=AssetDatabase.GetAllAssetPaths().Where(p=>p.StartsWith("Assets/")&&!AssetDatabase.IsValidFolder(p)).ToArray();
        scenes=all.Where(p=>p.EndsWith(".unity")).ToDictionary(p=>Path.GetFileNameWithoutExtension(p));
        master=File.ReadAllText(all.Single(p=>p.EndsWith("/MStage.asset")));
        stages.Clear();
        foreach(var p in all.Where(p=>Path.GetFileName(p).StartsWith("MStageMode")&&p.EndsWith(".asset"))){
            var line=File.ReadLines(p).FirstOrDefault(s=>s.StartsWith("  SceneName: "));
            if(line!=null)stages[p]=line.Substring(13).Trim();
        }
        paths=(tab==0?scenes.Values.AsEnumerable():tab==1?stages.Keys.AsEnumerable():tab==6?all.AsEnumerable():
            AssetDatabase.FindAssets(filters[tab],new[]{"Assets"}).Select(AssetDatabase.GUIDToAssetPath))
            .Where(p=>p.IndexOf(query,StringComparison.OrdinalIgnoreCase)>=0||(tab==1&&stages[p].IndexOf(query,StringComparison.OrdinalIgnoreCase)>=0)).OrderBy(p=>p).ToArray();
        scroll=Vector2.zero;
    }
    void OnGUI(){
        EditorGUI.BeginChangeCheck();
        tab=GUILayout.Toolbar(tab,names);
        query=EditorGUILayout.TextField("按名称或路径查找",query);
        if(EditorGUI.EndChangeCheck())Index();
        GUILayout.Label($"共 {paths.Length} 项    点击名称可在项目窗口中检查",EditorStyles.boldLabel);
        scroll=EditorGUILayout.BeginScrollView(scroll);
        int start=Mathf.Max(0,(int)(scroll.y/26)-1);
        int end=Math.Min(paths.Length,start+(int)(position.height/26)+3);
        GUILayout.Space(26*start);
        for(int i=start;i<end;i++){
            string p=paths[i],scene=tab==0?p:null,label=Path.GetFileName(p);
            if(tab==1){
                scenes.TryGetValue(stages[p],out scene);
                label=stages[p]+(master.Contains(AssetDatabase.AssetPathToGUID(p))?"   主表":"   其他配置")+(scene==null?"   缺场景":"");
            }
            var row=GUILayoutUtility.GetRect(0,26,GUILayout.ExpandWidth(true));
            if(GUI.Button(new Rect(row.x,row.y,row.width-95,23),new GUIContent(label,p),EditorStyles.miniButton)){
                Selection.activeObject=AssetDatabase.LoadMainAssetAtPath(p);EditorGUIUtility.PingObject(Selection.activeObject);
            }
            if(scene!=null){
                using(new EditorGUI.DisabledScope(EditorApplication.isPlayingOrWillChangePlaymode)){
                    if(GUI.Button(new Rect(row.xMax-90,row.y,90,23),"打开场景")&&EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())EditorSceneManager.OpenScene(scene);
                }
            }else if(GUI.Button(new Rect(row.xMax-90,row.y,90,23),"定位文件"))EditorUtility.RevealInFinder(p);
        }
        GUILayout.Space(26*(paths.Length-end));
        EditorGUILayout.EndScrollView();
    }
    public static void OpenWithTitle(){
        RecoveryCheck.OpenTitle();
        ShowBrowser();
    }
    public static void Verify(){
        RecoveryCheck.Run();
        var w=CreateInstance<RecoveredBrowser>();
        try{
            for(int i=0;i<w.names.Length;i++){w.tab=i;w.Index();Debug.Log("Browser "+w.names[i]+" "+w.paths.Length);if(w.paths.Length==0)throw new InvalidDataException(w.names[i]);}
            File.WriteAllLines("../../evidence/stages.csv",new[]{"scene,master,present,asset"}.Concat(w.stages.Select(pair=>string.Join(",",pair.Value,w.master.Contains(AssetDatabase.AssetPathToGUID(pair.Key)),w.scenes.ContainsKey(pair.Value),pair.Key))));
        } finally { DestroyImmediate(w); }
    }
}

