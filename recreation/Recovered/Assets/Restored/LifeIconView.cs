using UnityEngine;

namespace ExposureUnnoticed2.ObjectUI.InGame.LifePanel {
public class LifeIconView : MonoBehaviour {
    public GameObject frameImage;
    public GameObject fillImage;
    public void SetActive(bool active) {
        if(frameImage) frameImage.SetActive(active);
        if(fillImage) fillImage.SetActive(active);
    }
}
}
