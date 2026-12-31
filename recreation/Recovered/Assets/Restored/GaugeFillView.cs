using UnityEngine;
using UnityEngine.UI;

namespace Common.CommonUI.CommonGauge {
// Native CommonGauge.GaugeFillView: a single filled Image / scaled RectTransform front (no frame).
public class GaugeFillView : MonoBehaviour {
    public RectTransform GaugeFront;
    public Image GaugeFrontImage;
    public float initLength = 100f;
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
        if(GaugeFront) GaugeFront.SetSizeWithCurrentAnchors(RectTransform.Axis.Horizontal, initLength * Value);
        if(GaugeFrontImage && GaugeFrontImage.type == Image.Type.Filled) GaugeFrontImage.fillAmount = Value;
    }

    public void SetRate(float rate) { SetValue(rate); }
}
}
