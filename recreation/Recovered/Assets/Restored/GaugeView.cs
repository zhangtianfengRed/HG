using UnityEngine;
using UnityEngine.UI;

namespace Common.CommonUI.CommonGauge {
// Native CommonGauge.GaugeView: scales GaugeFront (RectTransform) between 0..lengthScale and drives GaugeFrontImage.fillAmount.
public class GaugeView : MonoBehaviour {
    public RectTransform GaugeFront;
    public RectTransform GaugeFrame;
    public Image GaugeFrontImage;
    public float initLength = 100f;
    public float length;
    public float lengthScale = 1f;
    public float Value {get; private set;}

    void Awake() { Init(); }

    public void Init() {
        if(!GaugeFront) GaugeFront = transform as RectTransform;
        if(!GaugeFrontImage && GaugeFront) GaugeFrontImage = GaugeFront.GetComponent<Image>();
        if(GaugeFront && initLength <= 0f) initLength = GaugeFront.sizeDelta.x;
    }

    public void SetValue(float rate) {
        if(!GaugeFront) Init();
        Value = Mathf.Clamp01(rate);
        if(GaugeFront) GaugeFront.SetSizeWithCurrentAnchors(RectTransform.Axis.Horizontal, initLength * Value * lengthScale);
        if(GaugeFrontImage) {
            if(GaugeFrontImage.type == Image.Type.Filled) GaugeFrontImage.fillAmount = Value;
        }
        length = initLength * Value;
    }

    public void SetRate(float rate) { SetValue(rate); }
    public void SetLength(float len) { SetValue(initLength > 0f ? len / initLength : 0f); }
}
}
