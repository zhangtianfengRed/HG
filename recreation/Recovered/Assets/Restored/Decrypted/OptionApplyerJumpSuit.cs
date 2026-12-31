using UnityEngine;

namespace ExposureUnnoticed2.Object3D.Player.Scripts.CosplayPartsOptionApplyer {
public class OptionApplyerJumpSuit : MonoBehaviour {
    public Material[] materialTypes;
    public GameObject[] zippers;
    public int partsId;

    public void ApplyMaterial(int index) {
        var r = GetComponent<SkinnedMeshRenderer>();
        if(r && materialTypes != null && index >= 0 && index < materialTypes.Length && materialTypes[index]) r.material = materialTypes[index];
    }
}
}
