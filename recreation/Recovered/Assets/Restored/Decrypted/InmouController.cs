using UnityEngine;

namespace ExposureUnnoticed2.Object3D.Player.Scripts.Other {
public class InmouController : MonoBehaviour {
    public bool IsHidden {get; private set;}
    void OnEnable() { Apply(); }
    public void OnChangeBody() { Apply(); }
    public void SetHide(bool hide) { IsHidden = hide; Apply(); }
    public void Apply() {
        var r = GetComponent<Renderer>();
        if(r) r.enabled = !IsHidden;
    }
}
}
