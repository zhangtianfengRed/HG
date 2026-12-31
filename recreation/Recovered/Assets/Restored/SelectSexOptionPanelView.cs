using UnityEngine;
using ExposureUnnoticed2.Scripts.UI;
using ExposureUnnoticed2.ObjectUI.OptionMenu;
namespace ExposureUnnoticed2.ObjectUI.SelectSexOptionPanel {
public class SelectSexOptionPanelView:MonoBehaviour {
    public CustomizeCheckItemView futanariView,peeView,sexView;
    public static bool FutanariDisable,PeeDisable,SexDisable;
    System.Action confirm,cancel;
    public void Initialize(System.Action onConfirm,System.Action onCancel){
        confirm=onConfirm;cancel=onCancel;
        futanariView.Initialize(true,v=>FutanariDisable=!v);
        peeView.Initialize(true,v=>PeeDisable=!v);
        sexView.Initialize(false,v=>SexDisable=!v);
    }
    public void OnClickCancel(){cancel?.Invoke();Destroy(gameObject);}
    public void OnClickDecide(){
        TitleSceneView.AnsweredFirstSexOption=true;
        TitleSceneView.Instance.StartCoroutine(NextFrame(confirm));
        Destroy(gameObject);
    }
    static System.Collections.IEnumerator NextFrame(System.Action action){yield return null;action();}
}
}
