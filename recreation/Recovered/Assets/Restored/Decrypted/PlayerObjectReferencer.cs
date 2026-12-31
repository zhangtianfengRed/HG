using UnityEngine;

namespace ExposureUnnoticed2.Object3D.Player.Scripts {
// Serialized fields in Player.prefab are kept by name so the recovered component binds without data loss:
// BreathVoiceSource, DownhillChecker, OnGroundedChecker, TerrainCheckCollider, AudioSources[].
public class PlayerObjectReferencer : MonoBehaviour {
    public AudioSource BreathVoiceSource;
    public AudioSource[] AudioSources;
}
}
