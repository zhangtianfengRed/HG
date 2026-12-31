using UnityEngine;

namespace ExposureUnnoticed2.Scripts.InGame {
// Native UiOptionApplyer: applies option toggles to HUD panel visibility and audio mixer volume.
public class UiOptionApplyer : MonoBehaviour {
    public GameObject faceCameraPanel;
    public GameObject bodyCameraPanel;
    public GameObject playerInfoPanel;
    public GameObject heartRatePanel;
    public GameObject ecstasyGauge;
    public GameObject compass;
    public GameObject missionPanel;
    public GameObject statusInfo;
    public GameObject shortcutPanel;
    public GameObject shortcutPanel2;
    public GameObject interactPanel;
    public GameObject heartBeatEffect;
    public GameObject manualPanel;
    public UnityEngine.Audio.AudioMixer audioMixer;
    public Transform missionPanelSizeTarget;

    public void Apply(bool faceCamera, bool bodyCamera, bool playerInfo, bool heartRate, bool ecstasy, bool compassOn, bool mission, bool status, bool shortcut, bool interact, bool heartBeat, bool manual) {
        if(faceCameraPanel) faceCameraPanel.SetActive(faceCamera);
        if(bodyCameraPanel) bodyCameraPanel.SetActive(bodyCamera);
        if(playerInfoPanel) playerInfoPanel.SetActive(playerInfo);
        if(heartRatePanel) heartRatePanel.SetActive(heartRate);
        if(ecstasyGauge) ecstasyGauge.SetActive(ecstasy);
        if(compass) compass.SetActive(compassOn);
        if(missionPanel) missionPanel.SetActive(mission);
        if(statusInfo) statusInfo.SetActive(status);
        if(shortcutPanel) shortcutPanel.SetActive(shortcut);
        if(shortcutPanel2) shortcutPanel2.SetActive(shortcut);
        if(interactPanel) interactPanel.SetActive(interact);
        if(heartBeatEffect) heartBeatEffect.SetActive(heartBeat);
        if(manualPanel) manualPanel.SetActive(manual);
        var ui = ExposureUnnoticed2.Object3D.IngameManager.InGameUiManager.Instance;
        if(ui) {
            ui.SetFaceCameraVisible(faceCamera);
            ui.SetBodyCameraVisible(bodyCamera);
        }
    }

    public void SetAudioMixerVolume(float volume) {
        if(audioMixer) audioMixer.SetFloat("MasterVolume", Mathf.Log10(Mathf.Max(0.0001f, volume)) * 20f);
    }
}
}
