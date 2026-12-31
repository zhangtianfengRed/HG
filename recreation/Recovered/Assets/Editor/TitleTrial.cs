using UnityEditor;
using UnityEngine;
using UnityEngine.UI;
using System.Linq;
using System;
using ExposureUnnoticed2.Scripts.UI;
using ExposureUnnoticed2.ObjectUI.SelectDifficultyPanel;
using ExposureUnnoticed2.ObjectUI.ChooseDildoPanelView;
using ExposureUnnoticed2.ObjectUI.SaveDataSelectPanel;
[InitializeOnLoad]
public static class TitleTrial {
    const string Key="Recovered.PlayTrial";
    static int step,frame;
    static double started,next;
    static TitleTrial(){if(SessionState.GetBool(Key,false))EditorApplication.update+=Tick;}
    public static void Run(){
        RecoveryCheck.OpenTitle();
        SessionState.SetBool(Key,true);
        EditorApplication.EnterPlaymode();
    }
    static void Click(Component root,string method,int id=0){
        var candidates=root.GetComponentsInChildren<Button>().Where(b=>b.onClick.GetPersistentEventCount()>0&&b.onClick.GetPersistentMethodName(0)==method).ToArray();
        Debug.Log("Trial click "+method+" count="+candidates.Length);
        var b=candidates[id];
        if(!b.IsInteractable())throw new Exception("disabled "+method);
        var ev=UnityEngine.EventSystems.EventSystem.current;
        if(!ev)throw new Exception("No EventSystem");
        var rect=(RectTransform)b.transform;
        Canvas.ForceUpdateCanvases();
        var canvas=b.GetComponentInParent<Canvas>().rootCanvas;
        var camera=canvas.renderMode==RenderMode.ScreenSpaceOverlay?null:canvas.worldCamera;
        var point=RectTransformUtility.WorldToScreenPoint(camera,rect.TransformPoint(rect.rect.center));
        var data=new UnityEngine.EventSystems.PointerEventData(ev){position=point};
        var hits=new System.Collections.Generic.List<UnityEngine.EventSystems.RaycastResult>();
        ev.RaycastAll(data,hits);
        var first=hits.Count>0?hits[0].gameObject:null;
        Debug.Log("Pointer "+method+" at="+point+" hit="+first+" target="+b.name+" match="+(first&&first.GetComponentInParent<Button>()==b));
        if(!first||first.GetComponentInParent<Button>()!=b)throw new Exception("Pointer blocked "+method);
        UnityEngine.EventSystems.ExecuteEvents.ExecuteHierarchy(first,data,UnityEngine.EventSystems.ExecuteEvents.pointerClickHandler);
    }
    static void End(int code){
        SessionState.SetBool(Key,false);
        EditorApplication.update-=Tick;
        EditorApplication.Exit(code);
    }
    static void VerifyPortal(int target,int count){
        var manager=UnityEngine.Object.FindObjectOfType<ExposureUnnoticed2.Scripts.InGame.PortalManager>();
        if(!manager||manager.Portals.Length!=count)throw new Exception("Portal inventory");
        var spawn=manager.GetSpawnPoint(target,0);
        if(!spawn||spawn.parent!=manager.GetPortalTransform(target)||manager.GetSpawnPoint(target,99))throw new Exception("Portal lookup");
        var active=manager.Portals.Where(p=>p.gameObject.activeInHierarchy).ToArray();
        if(active.Length!=1||active[0].StageType!=target)throw new Exception("Trial gating");
        active[0].OnChangeTime(0,true);
        if(!active[0].CanEntryByRank)throw new Exception("Entry limit");
        Debug.Log("Portal target "+target+" spawn "+spawn.position+" active "+active.Length+"/"+manager.Portals.Length);
    }
    static void Tick(){
        if(started==0)started=EditorApplication.timeSinceStartup;
        try{
            if(EditorApplication.timeSinceStartup-started>150)throw new Exception("Trial timeout "+step);
            if(EditorApplication.timeSinceStartup<next||!EditorApplication.isPlaying||Time.frameCount<frame+30)return;
            frame=Time.frameCount;
            var title=TitleSceneView.Instance;
            if(step==9){
                if(UnityEngine.SceneManagement.SceneManager.GetActiveScene().name!="Night_Demo 1")return;
                VerifyPortal(0,5);
                Debug.Log("Trial portals verified");
                End(0);return;
            }
            if(step==8){
                if(UnityEngine.SceneManagement.SceneManager.GetActiveScene().name!="Apartment")return;
                if(!ExposureUnnoticed2.Scripts.OtherScene.SpringboardLoadEmpty.IsPathSpringboardOnce)throw new Exception("springboard");
                Debug.Log("Trial flow passed to Apartment");
                VerifyPortal(10,1);
                step=9;
                if(SystemInfo.graphicsDeviceType==UnityEngine.Rendering.GraphicsDeviceType.Null)
                    QualitySettings.realtimeReflectionProbes=false;
                UnityEngine.SceneManagement.SceneManager.LoadScene("Night_Demo 1");
                next=EditorApplication.timeSinceStartup+1;
                return;
            }
            if(!title)throw new Exception("no title");
            switch(step){
                case 0:
                    if(!title.AtTitle)return;
                    Debug.Log("Trial title frame="+frame);
                    Click(title,"OnClickLanguage");break;
                case 1:
                    var language=UnityEngine.Object.FindObjectOfType<ChooseLanguageView>();
                    Click(language,"OnClickLanguage",2);
                    if(!title.GetComponentsInChildren<TMPro.TMP_Text>().Any(t=>t.text=="从头开始"))throw new Exception("Chinese title missing");
                    if(!title.logos[2].activeSelf||title.logos.Count(l=>l.activeSelf)!=1)throw new Exception("logo mismatch");
                    Click(language,"OnClickOk");break;
                case 2:
                    Click(title,"OnClickNewGame");break;
                case 3:
                    var difficulty=UnityEngine.Object.FindObjectOfType<SelectDifficultyPanelView>();
                    if(difficulty.Current!=2)throw new Exception("default");
                    Click(difficulty,"OnClickItem",1);
                    if(difficulty.Current!=1)throw new Exception("difficulty");
                    Click(difficulty,"OnClickDecide");break;
                case 4:
                    var save=UnityEngine.Object.FindObjectOfType<ManualSavePanelView>();
                    if(save.itemParent.childCount!=1||save.Difficulty!=1)throw new Exception("slot");
                    save.OnClickClose();break;
                case 5:
                    if(title.IsOpenChild)throw new Exception("modal");
                    Click(title,"OnClickNewGame");
                    break;
                case 6:
                    Click(UnityEngine.Object.FindObjectOfType<SelectDifficultyPanelView>(),"OnClickDecide");break;
                case 7:
                    Click(UnityEngine.Object.FindObjectOfType<ManualSavePanelView>().itemParent,"OnClick");break;
            }
            step++; next=EditorApplication.timeSinceStartup+0.8;
        }catch(Exception e){Debug.LogException(e);End(2);}
    }
}






