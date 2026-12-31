using UnityEngine;

namespace ExposureUnnoticed2.Object3D.Player.Scripts.CosplayPartsOptionApplyer {
public class OptionApplyerCommonOnlyColor : MonoBehaviour {
    public int cosplayType;
    public int partsId;
    public int[] targetMaterialIndexs;
    public SkinnedMeshRenderer meshRenderer;
    public int uniqueId;
    public Color color = Color.white;

    void Awake() { if(!meshRenderer) meshRenderer = GetComponent<SkinnedMeshRenderer>(); ApplyFromGameState(); }
    public void OnChangeEvent() { ApplyFromGameState(); }
    public void ApplyFromGameState(bool enabled = false) {
        if(!meshRenderer) return;
        var mats = meshRenderer.materials;
        if(targetMaterialIndexs == null) return;
        foreach(var idx in targetMaterialIndexs) {
            if(idx >= 0 && idx < mats.Length && mats[idx]) mats[idx].color = color;
        }
    }
}
}
