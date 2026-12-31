using UnityEngine;

namespace ExposureUnnoticed2.Object3D.Player.Scripts.CosplayPartsOptionApplyer {
public class OptionApplyerNinja : MonoBehaviour {
    public int partsId;
    public Texture[] textures;
    public int targetMatIndex;

    public void ApplyFromGameState(bool enabled = false) {
        var r = GetComponent<SkinnedMeshRenderer>();
        if(!r || textures == null || textures.Length == 0 || !textures[0]) return;
        var mats = r.materials;
        if(targetMatIndex >= 0 && targetMatIndex < mats.Length && mats[targetMatIndex]) mats[targetMatIndex].mainTexture = textures[0];
    }
}
}
