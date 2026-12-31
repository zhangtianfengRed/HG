using UnityEngine;

namespace ExposureUnnoticed2.Object3D.Light {
// Native StreetLightController: light contributes maxBareyasusa (0..1) to exposure; can be disabled by time change.
public class StreetLightController : MonoBehaviour {
    public int type = 1;
    public float maxBareyasusa = 1f;
    public bool isNoChangeByTime;
    public UnityEngine.Light targetLight;
    public bool IsOn {get; private set;}

    void Awake() { if(!targetLight) targetLight = GetComponentInChildren<UnityEngine.Light>(); }
    public void SetOn(bool on) {
        IsOn = on;
        if(targetLight) targetLight.enabled = on;
    }
    public void ApplyNight(bool night) {
        if(isNoChangeByTime) return;
        SetOn(!night);
    }
}
}
