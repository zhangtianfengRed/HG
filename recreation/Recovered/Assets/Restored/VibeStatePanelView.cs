using UnityEngine;
using UnityEngine.UI;

namespace ExposureUnnoticed2.ObjectUI.InGame.VIbeStatePanel {
// Native VibeStatePanelView: switches vibe/piston icons for the current VibrationModeType (0 Off, 1 Low, 2 High, 3 Random).
public class VibeStatePanelView : MonoBehaviour {
    public Image vibeImage;
    public Image pistonImage;
    public int currentVibeType;
    public int currentPistonMode;

    public void SetVibe(int mode) {
        currentVibeType = mode;
        if(vibeImage) vibeImage.enabled = mode != 0;
    }

    public void SetPiston(int mode) {
        currentPistonMode = mode;
        if(pistonImage) pistonImage.enabled = mode != 0;
    }
}
}
