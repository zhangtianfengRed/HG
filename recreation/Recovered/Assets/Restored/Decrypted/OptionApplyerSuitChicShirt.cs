using UnityEngine;

namespace ExposureUnnoticed2.Object3D.Player.Scripts.CosplayPartsOptionApplyer {
public class OptionApplyerSuitChicShirt : MonoBehaviour {
    public int partsId;
    public SkinnedMeshRenderer meshRenderer;
    public void ApplyFromGameState(bool enabled = false) { if(meshRenderer) meshRenderer.enabled = enabled; }
}
}
