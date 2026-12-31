using TMPro;
using UnityEngine;

namespace ExposureUnnoticed2.ObjectUI.InGame {
// Native IngameUiManualView: PC/pad key hint labels and parent switching.
public class IngameUiManualView : MonoBehaviour {
    public TextMeshProUGUI openCoat, closeCoat, openHip, dash, crouch, viewChange, ringMenu, poseRingMenu, menu, systemMenu, sexCumShot, sexMenu, sexSystemMenu;
    public GameObject pcParent, padParent, pcSexParent, padSexParent, hipPc, hipPad;
    public bool isPad;

    public void SetPad(bool pad) {
        isPad = pad;
        if(pcParent) pcParent.SetActive(!pad);
        if(padParent) padParent.SetActive(pad);
        if(pcSexParent) pcSexParent.SetActive(!pad);
        if(padSexParent) padSexParent.SetActive(pad);
        if(hipPc) hipPc.SetActive(!pad);
        if(hipPad) hipPad.SetActive(pad);
    }

    public void SetVisible(bool visible) { if(gameObject.activeSelf != visible) gameObject.SetActive(visible); }
}
}
