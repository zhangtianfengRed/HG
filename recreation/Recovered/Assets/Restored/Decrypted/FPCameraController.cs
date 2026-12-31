using UnityEngine;

namespace ExposureUnnoticed2.Object3D.Camera {
// Recovered from Player.prefab FirstPersonCameraParent (guid ed3f8ae232bf4b6c3397e8eeda90c83d).
// Native OnLateUpdate (0x18047a3b0) drives head bob/FOV from InputManager; the view transform itself is applied by
// BaseCameraController using the yaw/pitch owned by PlayerLocomotion.
public class FPCameraController : MonoBehaviour {
    public Vector3 targetOffset = new Vector3(0f, 1.31f, 0f);
    public Vector3 neckOffset = new Vector3(0f, 0.13f, 0.025f);
    public Transform child;
    public ExposureUnnoticed2.Object3D.Player.Scripts.PlayerController Owner {get; private set;}
    public float Pitch => Owner && Owner.Locomotion ? Owner.Locomotion.Pitch : 0f;
    public float Yaw => Owner && Owner.Locomotion ? Owner.Locomotion.Yaw : 0f;
    float bobPhase;
    float bobAmount;

    void Awake() {
        if(!child) {
            var t = transform.Find("FirstPersonCamera");
            if(t) child = t;
        }
    }

    public void Initialize(ExposureUnnoticed2.Object3D.Player.Scripts.PlayerController owner) {
        Owner = owner;
        if(!child) {
            var t = transform.Find("FirstPersonCamera");
            if(t) child = t;
        }
    }

    // View-space transform for the first-person camera: player eye + neck offset + subtle walk bob.
    public void ApplyTo(UnityEngine.Camera cam, float dt) {
        if(!cam) return;
        var loco = Owner ? Owner.Locomotion : null;
        if(!loco) return;
        bool moving = loco.CurrentMoveSpeed > 0.05f && loco.IsGrounded;
        if(moving) {
            bobPhase += dt * (loco.IsRunning ? 11f : 7.5f);
            bobAmount = Mathf.MoveTowards(bobAmount, loco.IsRunning ? 0.045f : 0.025f, dt * 0.2f);
        } else {
            bobAmount = Mathf.MoveTowards(bobAmount, 0f, dt * 0.25f);
        }
        float bobY = Mathf.Sin(bobPhase * 2f) * bobAmount;
        float bobX = Mathf.Sin(bobPhase) * bobAmount * 0.6f;
        Vector3 basePos = Owner.transform.position + Vector3.up * Owner.EyeHeight;
        Quaternion rot = Quaternion.Euler(loco.Pitch, loco.Yaw, 0f);
        Vector3 offset = neckOffset + new Vector3(bobX, bobY, 0f);
        cam.transform.position = basePos + rot * offset;
        cam.transform.rotation = rot;
    }
}
}
