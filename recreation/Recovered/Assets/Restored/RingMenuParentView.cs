using System.Collections.Generic;
using UnityEngine;
using ExposureUnnoticed2.Scripts.Base;

namespace ExposureUnnoticed2.ObjectUI.InGame.RingMenu {
// Native RingMenuParentView: owns the ring menu instances (common + skill rings), shortcut views and open/close state.
public class RingMenuParentView : MonoBehaviour {
    public static RingMenuParentView Instance {get; private set;}
    public GameObject ringMenuPrefab;
    public Transform menuParent;
    public CanvasGroup labelCanvasGroup;
    public CanvasGroup descriptionCanvasGroup;
    public ShortcutItemView[] shortcutItemViews;
    public GameObject shortcutItemParent;
    public GameObject shortcutItemParent2;
    public bool IsOpenRing {get; private set;}
    public bool lockOpen;
    public int currentSelectRingIndex;
    public int currentOpenType;
    public bool IsClickToAction;
    public SmoothFloat labelAlpha = new SmoothFloat(0f);
    public SmoothFloat descriptionAlpha = new SmoothFloat(0f);
    public RingMenuView CurrentRing {get; private set;}
    readonly List<RingMenuView> rings = new List<RingMenuView>();

    void Awake() { Instance = this; }
    void OnDestroy() { if(Instance == this) Instance = null; }

    public RingMenuView GetRing(int index) {
        while(rings.Count <= index) {
            if(!ringMenuPrefab || !menuParent) return null;
            var go = Instantiate(ringMenuPrefab, menuParent);
            var view = go.GetComponent<RingMenuView>();
            if(!view) view = go.GetComponentInChildren<RingMenuView>(true);
            if(!view) { Destroy(go); return null; }
            view.parentView = this;
            view.ringIndex = rings.Count;
            view.SetOpen(false);
            rings.Add(view);
        }
        return rings[index];
    }

    public void Open(int type, int ringIndex, RingMenuItemModel[] models) {
        if(lockOpen) return;
        currentOpenType = type;
        currentSelectRingIndex = ringIndex;
        var ring = GetRing(ringIndex);
        if(!ring) return;
        CurrentRing = ring;
        ring.SetModels(models);
        ring.SetOpen(true);
        IsOpenRing = true;
        labelAlpha.Set(1f);
        descriptionAlpha.Set(1f);
    }

    public void Close() {
        if(CurrentRing) CurrentRing.SetOpen(false);
        IsOpenRing = false;
        labelAlpha.Set(0f);
        descriptionAlpha.Set(0f);
    }

    public void SelectNext() { if(CurrentRing) CurrentRing.SelectNext(); }
    public void InvokeSelected() { if(CurrentRing) CurrentRing.InvokeSelected(); }

    void Update() {
        if(labelCanvasGroup) labelCanvasGroup.alpha = labelAlpha.Update(Time.unscaledDeltaTime);
        if(descriptionCanvasGroup) descriptionCanvasGroup.alpha = descriptionAlpha.Update(Time.unscaledDeltaTime);
    }
}
}
