using UnityEngine;

namespace ExposureUnnoticed2.Object3D.Player.Scripts {
// Minimal footstep/voice sound player on the player root (native PlayerSoundManager: audioSource, root, FootStepObjectDict).
// Footstep clips are taken from InGameSoundManager.footStep* arrays; surface type falls back to heel.
public class PlayerSoundManager : MonoBehaviour {
    public static PlayerSoundManager Instance {get; private set;}
    public AudioSource audioSource;
    public AudioSource audioDataAudioSource;
    public float lastFootSeTime;
    public float initVolume = 1f;
    PlayerController owner;
    int footIndex;

    public static PlayerSoundManager Get(PlayerController player) {
        if(!player) return null;
        var psm = player.GetComponent<PlayerSoundManager>();
        if(!psm) {
            psm = player.gameObject.AddComponent<PlayerSoundManager>();
            psm.owner = player;
            psm.audioSource = player.GetComponent<AudioSource>();
            if(!psm.audioSource) psm.audioSource = player.gameObject.AddComponent<AudioSource>();
            psm.audioSource.spatialBlend = 1f;
            psm.audioSource.playOnAwake = false;
        }
        Instance = psm;
        return psm;
    }

    public void PlayFootStep() {
        if(!owner) owner = PlayerController.Instance;
        if(!owner || !owner.Locomotion) return;
        var loco = owner.Locomotion;
        if(!loco.IsGrounded) return;
        if(Time.time - lastFootSeTime < (loco.IsRunning ? 0.28f : 0.45f)) return;
        lastFootSeTime = Time.time;
        var sm = ExposureUnnoticed2.Scripts.Sound.InGameSoundManager.Instance;
        AudioClip[] clips = null;
        if(sm) {
            if(loco.IsCrouching) clips = sm.footStepHeelCrouch != null && sm.footStepHeelCrouch.Length > 0 ? sm.footStepHeelCrouch : sm.footStepHeel;
            else if(loco.IsRunning) clips = sm.footStepHeelJog != null && sm.footStepHeelJog.Length > 0 ? sm.footStepHeelJog : sm.footStepHeel;
            else clips = sm.footStepHeel;
        }
        if(clips == null || clips.Length == 0 || !audioSource) return;
        var clip = clips[footIndex++ % clips.Length];
        if(clip) audioSource.PlayOneShot(clip, 0.6f * initVolume);
    }

    public void PlaySe(int seType) {
        var sm = ExposureUnnoticed2.Scripts.Sound.InGameSoundManager.Instance;
        if(sm) sm.PlaySeByType(seType, audioSource ? audioSource.transform : transform);
    }
}
}
