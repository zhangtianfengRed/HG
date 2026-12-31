using UnityEngine;
using UnityEngine.UI;

namespace ExposureUnnoticed2.Scripts.Base {
// Native AspectRatioApplyer: adjusts the CanvasScaler match/reference for 16:9 / 16:10 windows.
public class AspectRatioApplyer : MonoBehaviour {
    public CanvasScaler canvasScaler;
    public float baseWidth = 1920f;
    public float baseHeight = 1080f;

    void Awake() { if(!canvasScaler) canvasScaler = GetComponent<CanvasScaler>(); Apply(); }

    public void Apply() {
        if(!canvasScaler) return;
        float aspect = (float)Screen.width / Mathf.Max(1, Screen.height);
        canvasScaler.matchWidthOrHeight = aspect >= 16f / 9f ? 1f : 0f;
    }
}
}
