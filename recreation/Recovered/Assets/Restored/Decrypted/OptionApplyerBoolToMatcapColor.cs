using UnityEngine;

namespace ExposureUnnoticed2.Object3D.Player.Scripts.CosplayPartsOptionApplyer {
public class OptionApplyerBoolToMatcapColor : MonoBehaviour {
    public int CosplayType;
    public int partsId;
    public int targetMaterialIndex;
    public bool isBool2;
    public SkinnedMeshRenderer meshRenderer;
    public int uniqueId;
    public Color initMatCapColor = Color.white;
    public Color activeMatCapColor = Color.white;

    void Awake() { if(!meshRenderer) meshRenderer = GetComponent<SkinnedMeshRenderer>(); ApplyFromGameState(); }
    public void OnChangeEvent() { ApplyFromGameState(); }
    public void ApplyFromGameState(bool enabled = false) {
        if(!meshRenderer) return;
        var mats = meshRenderer.materials;
        if(targetMaterialIndex >= 0 && targetMaterialIndex < mats.Length && mats[targetMaterialIndex]) {
            mats[targetMaterialIndex].SetColor("_MatCapColor", enabled ? activeMatCapColor : initMatCapColor);
        }
    }
}
}
