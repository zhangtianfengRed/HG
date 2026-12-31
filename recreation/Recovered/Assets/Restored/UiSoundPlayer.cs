using UnityEngine;
using ExposureUnnoticed2.Scripts.Base;

namespace ExposureUnnoticed2.Scripts.Sound {
// Native UiSoundPlayer (0x180495760 Awake / 0x180495bd0 PlayOneShot / 0x180495de0 FadeStop).
public class UiSoundPlayer : MonoBehaviour {
    public static UiSoundPlayer Instance {get; private set;}
    public AudioSource audioSource;
    public AudioSource audioSourceBgm;
    public bool isFadeStop;
    public float initVolume = 1f;
    public SmoothFloat volumeScale = new SmoothFloat(1f);

    void Awake() {
        Instance = this;
        if(!audioSource) audioSource = gameObject.AddComponent<AudioSource>();
        audioSource.playOnAwake = false;
        audioSource.spatialBlend = 0f;
        initVolume = audioSource.volume;
    }

    void OnDestroy() { if(Instance == this) Instance = null; }

    public void PlayOneShot(AudioClip clip, float volume = 1f) {
        if(!clip || !audioSource) return;
        audioSource.PlayOneShot(clip, volume * volumeScale.Current);
    }

    public void PlayOneShotAudioData(AudioData data) {
        if(data == null || !data.Clip) return;
        PlayOneShot(data.Clip, data.Volume);
    }

    public void PlaySe(int seType) {
        var sm = InGameSoundManager.Instance;
        if(!sm) return;
        var d = sm.GetAudioData(seType);
        if(d != null) PlayOneShotAudioData(d);
        else PlayOneShot(sm.GetClip(seType), 0.8f);
    }

    public void FadeStop() { isFadeStop = true; }

    void Update() {
        float s = volumeScale.Update(Time.unscaledDeltaTime);
        if(audioSource) audioSource.volume = initVolume * s;
        if(isFadeStop && audioSource) {
            audioSource.volume = Mathf.MoveTowards(audioSource.volume, 0f, Time.unscaledDeltaTime * 2f);
            if(audioSource.volume <= 0.001f) { audioSource.Stop(); isFadeStop = false; }
        }
    }
}
}
