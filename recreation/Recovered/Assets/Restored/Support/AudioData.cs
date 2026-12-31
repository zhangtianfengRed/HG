using System;
using UnityEngine;

// Native .AudioData (global namespace, used by InGameSoundManager serialized fields: Clip + Volume).
[Serializable]
public class AudioData {
    public AudioClip Clip;
    public float Volume = 1f;
}
