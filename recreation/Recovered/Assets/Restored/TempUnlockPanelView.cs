using UnityEngine;
using UnityEngine.UI;
using ExposureUnnoticed2.Scripts.Base;

namespace ExposureUnnoticed2.ObjectUI.InGame.TempUnlockPanel {
// Native TempUnlockPanelView: radial progress (circleGauge/circle2Gauge) shown while unlocking handcuffs etc.
public class TempUnlockPanelView : MonoBehaviour {
    public GameObject contents;
    public Image circleGauge;
    public Image circle2Gauge;
    public CanvasGroup progressCanvasGroup;
    public SmoothFloat progressAlpha = new SmoothFloat(0f);
    public float lastActiveTime;

    public void Show(float progress) {
        lastActiveTime = Time.time;
        if(contents) contents.SetActive(true);
        if(circleGauge) circleGauge.fillAmount = Mathf.Clamp01(progress);
        if(circle2Gauge) circle2Gauge.fillAmount = Mathf.Clamp01(progress);
        progressAlpha.Set(1f);
    }

    public void Hide() { progressAlpha.Set(0f); }

    void Update() {
        float a = progressAlpha.Update(Time.unscaledDeltaTime);
        if(progressCanvasGroup) progressCanvasGroup.alpha = a;
        if(a <= 0.01f && contents && Time.time - lastActiveTime > 0.3f) contents.SetActive(false);
    }
}
}
