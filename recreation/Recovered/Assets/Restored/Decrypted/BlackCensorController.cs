using UnityEngine;

namespace ExposureUnnoticed2.Object3D.Player.Scripts.Other {
public class BlackCensorController : MonoBehaviour {
    public bool isCapsule;
    public bool isNoResize = true;
    public void SetCensor(bool on) {
        var r = GetComponent<Renderer>();
        if(r) r.enabled = on;
    }
}
}
