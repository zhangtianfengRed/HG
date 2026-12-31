using UnityEngine;

namespace ExposureUnnoticed2.Object3D.Player.Scripts.CosplayPartsOptionApplyer {
public class OptionApplyerNinjaOmen : MonoBehaviour {
    public int partsId;
    public GameObject normalParent;
    public GameObject faceParent;
    public Transform moveTarget;

    public void ApplyFromGameState(bool enabled = false) {
        if(normalParent) normalParent.SetActive(!enabled);
        if(faceParent) faceParent.SetActive(enabled);
    }
}
}
