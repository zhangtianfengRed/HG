using UnityEngine;
using UnityEngine.Rendering.PostProcessing;

namespace ExposureUnnoticed2.Scripts.InGame {
// Native VolumeController (0x1804c91a0 Awake, 0x1804c9340 SetPaniniProjection).
// Awake: volume = GetComponent<PostProcessVolume>(), layer = GetComponent<PostProcessLayer>(),
// lensDistortion = volume.profile.GetSettings(LensDistortion). SetPaniniProjection writes lensDistortion.active.
public class VolumeController : MonoBehaviour {
    [System.NonSerialized] public PostProcessVolume volume;
    [System.NonSerialized] public PostProcessLayer layer;
    [System.NonSerialized] public LensDistortion lensDistortion;
    public float paniniDistance = 0.01f;

    void Awake() {
        volume = GetComponent<PostProcessVolume>();
        layer = GetComponent<PostProcessLayer>();
        if(!layer) layer = FindObjectOfType<PostProcessLayer>();
        ResolveLensDistortion();
    }

    void ResolveLensDistortion() {
        if(!volume) volume = GetComponent<PostProcessVolume>();
        if(volume && volume.profile) volume.profile.TryGetSettings(out lensDistortion);
    }

    public void SetPaniniProjection(bool enabled) {
        if(!lensDistortion) ResolveLensDistortion();
        if(lensDistortion) lensDistortion.active = enabled;
        paniniDistance = enabled ? 0.01f : 0f;
    }
}
}
