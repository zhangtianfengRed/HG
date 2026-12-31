using UnityEngine;

namespace ExposureUnnoticed2.Object3D.Player.Scripts.CosplayPartsOptionApplyer {
public class OptionApplyerChackBikiniPants : MonoBehaviour {
    public SkinnedMeshRenderer meshRenderer;
    public int uniqueId;
    public bool IsChecked {get; private set;}

    public void SetChecked(bool value) {
        IsChecked = value;
        if(meshRenderer) meshRenderer.enabled = value;
    }
    public void ApplyFromGameState(bool enabled = false) { SetChecked(enabled); }
    public void OnChangeEvent() { }
}
}
