using TMPro;
using UnityEngine;

namespace ExposureUnnoticed2.ObjectUI.InGame.RingMenu {
public class RingMenuItemModel {
    public int InputType;
    public int RingItemType;
    public System.Action OnSelect;
    public string NameKey;
    public int Index;
}

public class RingItemView : MonoBehaviour {
    public TextMeshProUGUI actionName;
    public Animator animator;
    public RingMenuItemModel Model {get; private set;}
    public bool IsRelease {get; private set;}

    public void SetModel(RingMenuItemModel model) {
        Model = model;
        if(actionName) actionName.text = model != null ? model.NameKey : "";
        SetActiveState(false);
    }

    public void SetActiveState(bool active) {
        if(animator) animator.SetBool("IsActive", active);
        if(actionName) actionName.gameObject.SetActive(active || (Model != null && !string.IsNullOrEmpty(Model.NameKey)));
    }

    public void SetRelease(bool release) { IsRelease = release; }
    public void Invoke() { if(Model != null && !IsRelease) Model.OnSelect?.Invoke(); }
}
}
