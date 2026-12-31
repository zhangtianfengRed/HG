using UnityEngine;

namespace ExposureUnnoticed2.Object3D.ScenePlops.ConbiniBoxFog {
// Native BoxFogController: box fog volume colour interpolated between daytimeColor and nightColor.
public class BoxFogController : MonoBehaviour {
    public Color daytimeColor = Color.white;
    public Color nightColor = new Color(1f, 0.9254902f, 0.7921569f, 1f);
    public float NightBlend {get; private set;}

    public void SetNightBlend(float t) {
        NightBlend = Mathf.Clamp01(t);
        var col = Color.Lerp(daytimeColor, nightColor, NightBlend);
        var r = GetComponent<Renderer>();
        if(r && r.material) r.material.color = col;
    }
}
}
