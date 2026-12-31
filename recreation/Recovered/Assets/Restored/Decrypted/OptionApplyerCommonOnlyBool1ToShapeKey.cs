using UnityEngine;

namespace ExposureUnnoticed2.Object3D.Player.Scripts.CosplayPartsOptionApplyer {
// Native OptionApplyerCommonOnlyBool1ToShapeKey: toggles a shape key weight when the cosplay option is enabled.
public class OptionApplyerCommonOnlyBool1ToShapeKey : MonoBehaviour {
    public int cosplayType;
    public int partsId;
    public int shapeKeyIndex;
    public int activeBlend = 100;
    public SkinnedMeshRenderer meshRenderer;
    public int uniqueId;

    void Awake() { if(!meshRenderer) meshRenderer = GetComponent<SkinnedMeshRenderer>(); ApplyFromGameState(); }
    public void OnChangeEvent() { ApplyFromGameState(); }
    public void ApplyFromGameState(bool enabled = false) {
        if(!meshRenderer || !meshRenderer.sharedMesh) return;
        if(shapeKeyIndex < 0 || shapeKeyIndex >= meshRenderer.sharedMesh.blendShapeCount) return;
        meshRenderer.SetBlendShapeWeight(shapeKeyIndex, enabled ? activeBlend : 0f);
    }
}
}
