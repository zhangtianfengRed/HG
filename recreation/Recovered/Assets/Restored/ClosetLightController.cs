using UnityEngine;

namespace ExposureUnnoticed2.Object3D.ScenePlops.ClosetLight {
public class ClosetLightController : MonoBehaviour {
    public GameObject closetLightObject;
    public GameObject noClosetLightObject;
    public bool IsClosetLightOn {get; private set;}

    public void SetClosetLight(bool on) {
        IsClosetLightOn = on;
        if(closetLightObject) closetLightObject.SetActive(on);
        if(noClosetLightObject) noClosetLightObject.SetActive(!on);
    }
}
}
