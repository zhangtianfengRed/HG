using UnityEngine;
using ExposureUnnoticed2.Object3D.IngameManager;
using ExposureUnnoticed2.ObjectUI.SaveDataSelectPanel;
using Common.CommonUI;
namespace ExposureUnnoticed2.ObjectUI.SelectDifficultyPanel {
public class SelectDifficultyPanelView:MonoBehaviour {
    public TMPro.TextMeshProUGUI descriptionText;
    public HadakaCoat.ObjectsUi.Common.Button.ButtonView decideButton;
    public GameObject realButton;
    public Transform buttonParent;
    public int Current{get;private set;}
    System.Action cancel;
    static readonly string[] descriptions={"casual","easy2","original","real"};
    public void Initialize(System.Action onCancel){
        cancel=onCancel;
        // New profile has no IsReleaseDifficultyReal flag.
        realButton.SetActive(false);
        decideButton.SetMask(true);
        OnClickItem(2);
    }
    public void OnClickItem(int id){
        Current=id;
        descriptionText.text=CommonTextView.Translate("ui_difficulty_description_"+descriptions[id],descriptionText.text);
        decideButton.SetMask(false);
    }
    public void OnClickCancel(){cancel?.Invoke();Destroy(gameObject);}
    public void OnClickDecide(){
        var panel=AssetReferencer.Open<ManualSavePanelView>(AssetReferencer.Catalog.ManualSavePanel,transform.parent);
        panel.Initialize(Current,cancel);
        Destroy(gameObject);
    }
}
}
