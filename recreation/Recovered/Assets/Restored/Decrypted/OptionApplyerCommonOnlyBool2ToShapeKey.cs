using UnityEngine;

namespace ExposureUnnoticed2.Object3D.Player.Scripts.CosplayPartsOptionApplyer {
public class OptionApplyerCommonOnlyBool2ToShapeKey : MonoBehaviour {
    public int cosplayType;
    public int partsId;
    public int shapeKeyIndex;
    public int activeBlend = 100;
    public bool isInverse;
    public SkinnedMeshRenderer meshRenderer;
    public int uniqueId;

    void Awake() { if(!meshRenderer) meshRenderer = GetComponent<SkinnedMeshRenderer>(); ApplyFromGameState(); }
    public void OnChangeEvent() { ApplyFromGameState(); }
    public void ApplyFromGameState(bool enabled = false) {
        if(!meshRenderer || !meshRenderer.sharedMesh) return;
        if(shapeKeyIndex < 0 || shapeKeyIndex >= meshRenderer.sharedMesh.blendShapeCount) return;
        bool on = isInverse ? !enabled : enabled;
        meshRenderer.SetBlendShapeWeight(shapeKeyIndex, on ? activeBlend : 0f);
    }
}
}
