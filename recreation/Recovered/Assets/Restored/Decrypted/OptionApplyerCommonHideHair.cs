using UnityEngine;

namespace ExposureUnnoticed2.Object3D.Player.Scripts.CosplayPartsOptionApplyer {
public class OptionApplyerCommonHideHair : MonoBehaviour {
    public int cosplayType;
    public int partsId;
    public SkinnedMeshRenderer meshRenderer;
    public int uniqueId;

    void Awake() { if(!meshRenderer) meshRenderer = GetComponent<SkinnedMeshRenderer>(); ApplyFromGameState(); }
    public void OnChangeEvent() { ApplyFromGameState(); }
    public void ApplyFromGameState(bool hideHair = false) { if(meshRenderer) meshRenderer.enabled = !hideHair; }
}
}
