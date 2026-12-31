using UnityEngine;
using Common.CommonUI;
using ExposureUnnoticed2.Scripts.UI;
namespace ExposureUnnoticed2.ObjectUI.ChooseDildoPanelView {
public class ChooseLanguageView:MonoBehaviour {
    public System.Action closed;
    public void OnClickLanguage(int id){
        CommonTextView.SetLanguage(id);
        TitleSceneView.Instance.RefreshLogo();
    }
    public void OnClickOk(){closed?.Invoke();Destroy(gameObject);}
}
}
