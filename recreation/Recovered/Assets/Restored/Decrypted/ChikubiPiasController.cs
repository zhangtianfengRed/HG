using UnityEngine;

namespace ExposureUnnoticed2.Object3D.Player.Scripts.Other {
public class ChikubiPiasController : MonoBehaviour {
    public bool IsAttached {get; private set;}
    void OnEnable() { OnChangeBody(); }
    public void OnChangeBody() { }
    public void SetAttached(bool on) {
        IsAttached = on;
        var r = GetComponent<Renderer>();
        if(r) r.enabled = on;
    }
}
}
