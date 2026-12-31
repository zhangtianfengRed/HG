using TMPro;
using UnityEngine;
using ExposureUnnoticed2.Scripts.Base;

namespace ExposureUnnoticed2.ObjectUI.InGame.HeatBeatPanel {
// Native HeartRatePanelView: heartbeat vignette alpha + animator speed + text + audio from PlayerHeartBeat.HeartRate.
public class HeartRatePanelView : MonoBehaviour {
    public const float UpdateBeatInterval = 0.2f;
    public const int NoVignette = 0;
    public CanvasGroup vignetteCanvas;
    public SmoothFloat audioVolumeScale = new SmoothFloat(0f);
    public TextMeshProUGUI heartRateText;
    public float lastUpdateTime;
    public Animator animator;
    public AudioSource audioSource;
    public float displayHeartRate;
    public bool hideVignette;

    void Update() {
        var player = ExposureUnnoticed2.Object3D.Player.Scripts.PlayerController.Instance;
        if(!player) {
            if(vignetteCanvas) vignetteCanvas.alpha = 0f;
            return;
        }
        float rate = player.HeartRate;
        displayHeartRate = rate;
        float normalized = Mathf.Clamp01((rate - 70f) / 100f);
        if(vignetteCanvas) vignetteCanvas.alpha = hideVignette ? 0f : Mathf.Lerp(vignetteCanvas.alpha, normalized * 0.75f, Time.deltaTime * 4f);
        if(heartRateText) heartRateText.text = Mathf.RoundToInt(rate).ToString();
        if(animator) animator.speed = Mathf.Lerp(0.8f, 2.2f, normalized);
        if(audioSource) {
            audioVolumeScale.Set(normalized * 0.8f);
            audioVolumeScale.Update(Time.deltaTime);
            audioSource.volume = audioVolumeScale.Current;
        }
    }
}
}
