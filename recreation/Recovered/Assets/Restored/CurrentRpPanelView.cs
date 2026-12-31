using TMPro;
using UnityEngine;

namespace ExposureUnnoticed2.ObjectUI.CurrentRpPanel {
// Native CurrentRpPanelView: RP readout with earn/lose colour state.
public class CurrentRpPanelView : MonoBehaviour {
    public TextMeshProUGUI rpText;
    public bool isEarnRp;
    public float DisplayedRp {get; private set;}

    public void SetRp(float rp, bool earn = true) {
        isEarnRp = earn;
        DisplayedRp = rp;
        if(rpText) rpText.text = Mathf.RoundToInt(rp).ToString();
    }
}
}
