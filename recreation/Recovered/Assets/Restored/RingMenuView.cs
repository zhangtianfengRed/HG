using UnityEngine;
using ExposureUnnoticed2.Scripts.Base;

namespace ExposureUnnoticed2.ObjectUI.InGame.RingMenu {
// Native RingMenuView: a single radial ring of RingItemView entries. Simplified: keeps items, selection index and
// invokes the selected RingMenuItemModel.OnSelect callback.
public class RingMenuView : MonoBehaviour {
    public RectTransform ringDirectRect;
    public RectTransform content;
    public CanvasGroup ringCanvasGroup;
    public int aaa;
    public float bbb;
    public int currentState;
    public Animator animator;
    public RingItemView[] itemView;
    public RingItemView currentSelectView;
    public int ringShortCutIndex;
    public Vector2 mouseWeight;
    public float currentAngle;
    public bool isByLongPress;
    public int targetKey;
    public System.Action<RingMenuItemModel> onInvokeCommand;
    public int ringIndex;
    public RingMenuParentView parentView;
    public SmoothFloat positionX = new SmoothFloat(0f);
    public SmoothFloat ringAlpha = new SmoothFloat(0f);
    public RingMenuItemModel[] Models {get; private set;}
    public int SelectedIndex {get; private set;}

    public void SetModels(RingMenuItemModel[] models) {
        Models = models;
        if(itemView != null) {
            for(int i = 0; i < itemView.Length; i++) {
                if(itemView[i]) itemView[i].SetModel(models != null && i < models.Length ? models[i] : null);
            }
        }
        SelectedIndex = 0;
        UpdateSelection();
    }

    public void SetOpen(bool open) {
        currentState = open ? 1 : 0;
        ringAlpha.Set(open ? 1f : 0f);
        if(animator) animator.SetBool("IsShow", open);
        if(ringCanvasGroup) ringCanvasGroup.alpha = open ? 1f : 0f;
        gameObject.SetActive(open);
    }

    public void Select(int index) {
        if(Models == null || Models.Length == 0) return;
        SelectedIndex = (index % Models.Length + Models.Length) % Models.Length;
        UpdateSelection();
    }

    public void SelectNext() { Select(SelectedIndex + 1); }

    public void InvokeSelected() {
        if(Models == null || Models.Length == 0) return;
        var model = Models[SelectedIndex];
        model?.OnSelect?.Invoke();
        onInvokeCommand?.Invoke(model);
    }

    void UpdateSelection() {
        if(itemView == null) return;
        for(int i = 0; i < itemView.Length; i++) if(itemView[i]) itemView[i].SetActiveState(i == SelectedIndex);
        currentSelectView = itemView.Length > SelectedIndex ? itemView[SelectedIndex] : null;
    }

    void Update() {
        float a = ringAlpha.Update(Time.unscaledDeltaTime);
        if(ringCanvasGroup) ringCanvasGroup.alpha = a;
    }
}
}
