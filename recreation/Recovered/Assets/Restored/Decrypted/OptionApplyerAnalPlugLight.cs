using UnityEngine;

namespace ExposureUnnoticed2.Object3D.Player.Scripts.CosplayPartsOptionApplyer {
public class OptionApplyerAnalPlugLight : MonoBehaviour {
    public UnityEngine.Light[] lights;
    public LensFlare lensFlare;
    public GameObject parent;
    public SkinnedMeshRenderer meshRenderer;
    public int uniqueId;
    public Animator animator;

    public void SetLight(bool on) {
        if(lights != null) foreach(var l in lights) if(l) l.enabled = on;
        if(lensFlare) lensFlare.enabled = on;
    }
}
}
