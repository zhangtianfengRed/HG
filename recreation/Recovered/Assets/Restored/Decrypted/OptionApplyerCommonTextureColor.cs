using UnityEngine;

namespace ExposureUnnoticed2.Object3D.Player.Scripts.CosplayPartsOptionApplyer {
public class OptionApplyerCommonTextureColor : MonoBehaviour {
    public int cosplayType;
    public int partsId;
    public Texture[] textures;
    public int[] targetMaterialIndexs;
    public SkinnedMeshRenderer meshRenderer;
    public int uniqueId;

    void Awake() { if(!meshRenderer) meshRenderer = GetComponent<SkinnedMeshRenderer>(); ApplyFromGameState(); }
    public void OnChangeEvent() { ApplyFromGameState(); }
    public void ApplyFromGameState(bool enabled = false) {
        if(!meshRenderer || textures == null || targetMaterialIndexs == null) return;
        var mats = meshRenderer.materials;
        for(int i = 0; i < targetMaterialIndexs.Length && i < textures.Length; i++) {
            int idx = targetMaterialIndexs[i];
            if(idx >= 0 && idx < mats.Length && mats[idx] && textures[i]) mats[idx].mainTexture = textures[i];
        }
    }
}
}
