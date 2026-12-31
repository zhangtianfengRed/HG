using UnityEngine;

namespace ExposureUnnoticed2.Object3D.ScenePlops.WallFog {
public class WallFogController : MonoBehaviour {
    public float density = 1f;
    public void SetDensity(float d) {
        density = d;
        var r = GetComponent<Renderer>();
        if(r && r.material) r.material.SetFloat("_Density", d);
    }
}
}
