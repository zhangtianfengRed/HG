using UnityEngine;

namespace ExposureUnnoticed2.Object3D.Player.Scripts.CosplayPartsOptionApplyer {
public class OptionApplyerLzJailer : MonoBehaviour {
    public Material[] materialTextureTypes;
    public Texture[] matcapTexture;
    public int partsId;
    public int targetMaterialIndex;

    public void ApplyFromGameState(bool enabled = false) {
        var r = GetComponent<SkinnedMeshRenderer>();
        if(!r) return;
        var mats = r.materials;
        if(targetMaterialIndex >= 0 && targetMaterialIndex < mats.Length && mats[targetMaterialIndex] && matcapTexture != null && matcapTexture.Length > 0 && matcapTexture[0])
            mats[targetMaterialIndex].mainTexture = matcapTexture[0];
    }
}
}
