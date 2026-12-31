using System.Collections.Generic;
using UnityEngine;
using ExposureUnnoticed2.Scripts.Base;

namespace ExposureUnnoticed2.Scripts.Sound {
// Native BgmController (0x1804921a0 Initialize / 0x180492650 Play / 0x180492740 ChangeBgm): plays daytimeBgm/nightBgm
// SeType clips through two cross-faded AudioSources.
public class BgmController : MonoBehaviour {
    public const float FadeTime = 1.2f;
    public static BgmController Instance {get; private set;}
    public int daytimeBgm = 24;   // SeType.SuburbsDaytime
    public int nightBgm = 25;     // SeType.SyburbsNight
    public float fadeTransBgmTimeRate = 0.99f;
    public bool playOnAwake = true;
    public AudioSource[] bgmSources;
    public int currentAudioSourceIndex;
    public SmoothFloat bgmVolumeScale = new SmoothFloat(1f);
    public SmoothFloat bgmVolumeScaleByOverride = new SmoothFloat(1f);
    public SmoothFloat bgmVolumeScaleByTimeStop = new SmoothFloat(1f);
    public SmoothFloat elevatorOutsideVolumeScale = new SmoothFloat(1f);
    public float initVolume = 0.5f;
    public bool isPlay;
    public int currentSeType;
    public bool IsNight {get; set;}
    float fadeOutTimer;

    void Awake() {
        Instance = this;
        if(bgmSources == null || bgmSources.Length == 0) {
            bgmSources = new AudioSource[2];
            for(int i = 0; i < 2; i++) {
                bgmSources[i] = gameObject.AddComponent<AudioSource>();
                bgmSources[i].loop = true;
                bgmSources[i].playOnAwake = false;
                bgmSources[i].volume = 0f;
                bgmSources[i].spatialBlend = 0f;
            }
        }
    }

    void OnDestroy() { if(Instance == this) Instance = null; }

    void Start() {
        if(playOnAwake) Initialize();
    }

    public void Initialize() {
        var seType = IsNight ? nightBgm : daytimeBgm;
        ChangeBgm(seType, true);
    }

    public AudioSource GetCurrentAudioSource() {
        if(bgmSources == null || bgmSources.Length == 0) return null;
        return bgmSources[Mathf.Clamp(currentAudioSourceIndex, 0, bgmSources.Length - 1)];
    }

    public AudioClip ResolveClip(int seType) {
        var sm = InGameSoundManager.Instance;
        if(sm) return sm.GetClip(seType);
        return null;
    }

    public void Play() {
        var src = GetCurrentAudioSource();
        if(!src) return;
        if(!src.clip) src.clip = ResolveClip(currentSeType);
        if(src.clip) src.Play();
        isPlay = true;
    }

    public void Stop() {
        if(bgmSources != null) foreach(var s in bgmSources) if(s) s.Stop();
        isPlay = false;
    }

    public void ChangeBgm(int seType, bool immediate = false) {
        currentSeType = seType;
        var clip = ResolveClip(seType);
        if(bgmSources == null || bgmSources.Length == 0) return;
        int next = (currentAudioSourceIndex + 1) % bgmSources.Length;
        var src = bgmSources[next];
        if(src) {
            src.clip = clip;
            src.loop = true;
            src.volume = immediate ? initVolume * bgmVolumeScale.Current : 0f;
            if(clip) src.Play();
        }
        if(immediate && bgmSources.Length > 1) {
            var old = bgmSources[currentAudioSourceIndex];
            if(old && old != src) old.Stop();
        }
        currentAudioSourceIndex = next;
        isPlay = clip != null;
    }

    public void ChangeAudioSource(int index) {
        if(bgmSources == null || index < 0 || index >= bgmSources.Length) return;
        currentAudioSourceIndex = index;
    }

    public void SetVolumeScaleByOverride(float scale) { bgmVolumeScaleByOverride.Set(scale); }

    public void OnTransitionStageEvent() { }
    public void OnBgmControlEvent(bool play) { if(play) Play(); else Stop(); }

    void Update() {
        float scale = bgmVolumeScale.Update(Time.unscaledDeltaTime) * bgmVolumeScaleByOverride.Update(Time.unscaledDeltaTime) * bgmVolumeScaleByTimeStop.Update(Time.unscaledDeltaTime) * elevatorOutsideVolumeScale.Update(Time.unscaledDeltaTime);
        if(bgmSources != null) {
            for(int i = 0; i < bgmSources.Length; i++) {
                var s = bgmSources[i];
                if(!s || !s.isPlaying) continue;
                float target = (i == currentAudioSourceIndex && isPlay) ? initVolume * scale : 0f;
                s.volume = Mathf.MoveTowards(s.volume, target, Time.unscaledDeltaTime * (target > s.volume ? 1f / FadeTime : fadeTransBgmTimeRate / FadeTime));
            }
        }
    }
}
}
