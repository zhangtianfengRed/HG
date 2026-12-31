using UnityEngine;
using ExposureUnnoticed2.Scripts.Base;

namespace ExposureUnnoticed2.ObjectUI.BlurCanvas {
// Native BlurCanvasController: fades a CanvasGroup between transparent and blurred overlay state.
public class BlurCanvasController : MonoBehaviour {
    public static bool isActive;
    public SmoothFloat alpha = new SmoothFloat(0f);
    public CanvasGroup canvasGroup;
    public float lastApplyAlpha = -1f;

    void Awake() { if(!canvasGroup) canvasGroup = GetComponent<CanvasGroup>(); }
    public void SetBlur(bool active) { isActive = active; alpha.Set(active ? 1f : 0f); }

    void Update() {
        if(!canvasGroup) return;
        float a = alpha.Update(Time.unscaledDeltaTime);
        if(!Mathf.Approximately(a, lastApplyAlpha)) {
            canvasGroup.alpha = a;
            lastApplyAlpha = a;
        }
    }
}
}
