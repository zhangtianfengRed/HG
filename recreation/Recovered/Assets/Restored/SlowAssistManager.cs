using UnityEngine;
using Common.CommonUI.CommonGauge;
using ExposureUnnoticed2.Scripts.Base;

namespace ExposureUnnoticed2.Scripts.InGame {
// Native SlowAssistManager: bullet-time skill gauge + slow-in/out/gogogo audio; slows Time.timeScale while active.
public class SlowAssistManager : MonoBehaviour {
    public const float SlowScale = 0.35f;
    public const float RiseTimePerSecond = 0.4f;
    public static SlowAssistManager Instance {get; private set;}
    public GaugeView remainTimeGauge;
    public Animator viewAnimator;
    public AudioSource slowInAudioSource;
    public AudioSource slowOutAudioSource;
    public AudioSource gogogoAudioSource;
    public SmoothFloat currentTimeScale = new SmoothFloat(1f);
    public SmoothFloat currentGogogoVolume = new SmoothFloat(0f);
    public int currentState; // 0 idle, 1 slow
    public float maxSlowRemainTime = 3f;
    public float remainTime;
    public bool IsActive => currentState == 1;

    void Awake() { Instance = this; }

    public void StartSlow(float duration = 3f) {
        if(currentState == 1) { remainTime = Mathf.Max(remainTime, duration); return; }
        currentState = 1;
        remainTime = duration;
        maxSlowRemainTime = Mathf.Max(maxSlowRemainTime, duration);
        if(slowInAudioSource && slowInAudioSource.clip) slowInAudioSource.Play();
        if(viewAnimator) viewAnimator.SetBool("IsSlow", true);
    }

    public void EndSlow() {
        if(currentState == 0) return;
        currentState = 0;
        remainTime = 0f;
        if(slowOutAudioSource && slowOutAudioSource.clip) slowOutAudioSource.Play();
        if(viewAnimator) viewAnimator.SetBool("IsSlow", false);
        currentTimeScale.SetImmediate(1f);
        Time.timeScale = 1f;
    }

    void Update() {
        if(currentState == 1) {
            remainTime -= Time.unscaledDeltaTime;
            if(remainTime <= 0f) EndSlow();
        }
        float targetScale = currentState == 1 ? SlowScale : 1f;
        currentTimeScale.Set(targetScale);
        currentTimeScale.Update(Time.unscaledDeltaTime);
        if(TestHooks.KeepTimeScale) Time.timeScale = currentTimeScale.Current;
        if(remainTimeGauge) remainTimeGauge.SetValue(maxSlowRemainTime > 0f ? remainTime / maxSlowRemainTime : 0f);
        currentGogogoVolume.Set(currentState == 1 && remainTime < 0.8f ? 1f : 0f);
        currentGogogoVolume.Update(Time.unscaledDeltaTime);
        if(gogogoAudioSource) gogogoAudioSource.volume = currentGogogoVolume.Current;
    }

    public static class TestHooks { public static bool KeepTimeScale = true; }
}
}
