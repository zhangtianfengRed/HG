using UnityEngine;

namespace ExposureUnnoticed2.Object3D.ScenePlops.RedWall {
// Native RedWallController: boundary wall shown while the player is in a restricted area.
public class RedWallController : MonoBehaviour {
    public bool IsActive {get; private set;}
    public void SetActive(bool active) {
        IsActive = active;
        var r = GetComponent<Renderer>();
        if(r) r.enabled = active;
        var c = GetComponent<Collider>();
        if(c) c.enabled = active;
    }
}
}
