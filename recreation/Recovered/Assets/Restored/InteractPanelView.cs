using TMPro;
using UnityEngine;

namespace ExposureUnnoticed2.ObjectUI.InteractPanel {
// Native InteractPanelView: contents root + prompt text, shown while the player stands inside an InteractAreaController.
public class InteractPanelView : MonoBehaviour {
    public GameObject contents;
    public TextMeshProUGUI text;
    public string CurrentText {get; private set;}

    public void Show(string message) {
        CurrentText = message;
        if(text) text.text = message;
        if(contents) contents.SetActive(true);
    }

    public void Hide() {
        CurrentText = null;
        if(contents) contents.SetActive(false);
    }
}
}
