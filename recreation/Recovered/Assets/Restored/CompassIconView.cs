using UnityEngine;

namespace ExposureUnnoticed2.ObjectUI.InGame.Compass {
public class CompassIconView : MonoBehaviour {
    public GameObject clothesIcon;
    public GameObject keyIcon;
    public GameObject switchIcon;
    public GameObject portalIcon;
    public void SetType(int type) {
        if(clothesIcon) clothesIcon.SetActive(type == 1);
        if(keyIcon) keyIcon.SetActive(type == 2);
        if(switchIcon) switchIcon.SetActive(type == 3);
        if(portalIcon) portalIcon.SetActive(type == 4);
    }
}
}
