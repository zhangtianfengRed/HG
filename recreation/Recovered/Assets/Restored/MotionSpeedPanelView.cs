using TMPro;
using UnityEngine;
using ExposureUnnoticed2.Scripts.Base;

namespace ExposureUnnoticed2.ObjectUI.InGame.MotionSpeedPanel {
// Native MotionSpeedPanelView: shows the selected motion speed level for remainShowTime seconds with fade.
public class MotionSpeedPanelView : MonoBehaviour {
    public TextMeshProUGUI scaleText;
    public RectTransform currentSelectObject;
    public CanvasGroup canvasGroup;
    public int currentViewIndex;
    public float currentAlpha;
    public SmoothFloat alpha = new SmoothFloat(0f);
    public float remainShowTime;
    public bool alreadyHideStart;
    public float showTime = 1.6f;

    public void Show(int index, string label = null) {
        currentViewIndex = index;
        if(scaleText && label != null) scaleText.text = label;
        remainShowTime = showTime;
        alreadyHideStart = false;
        alpha.Set(1f);
    }

    public void Hide() { alpha.Set(0f); }

    void Update() {
        if(remainShowTime > 0f) {
            remainShowTime -= Time.unscaledDeltaTime;
            if(remainShowTime <= 0f) alpha.Set(0f);
        }
        currentAlpha = alpha.Update(Time.unscaledDeltaTime);
        if(canvasGroup) canvasGroup.alpha = currentAlpha;
    }
}
}
