using UnityEngine;

namespace ExposureUnnoticed2.Object3D.Camera {
// ThirdPersonCamera object (scene script id -809183159). Native TPCameraController (0x18047d1f0..) orbits a cameraTarget
// behind the player at cameraMaxDistance with sphere-cast collision (CalcCameraDistance 0x18047e800).
public class TPCameraController : MonoBehaviour {
    public Transform cameraTarget;
    public float cameraMaxDistance = 1.6f;
    public float Yaw {get; set;}
    public float Pitch {get; set;}
    public ExposureUnnoticed2.Object3D.Player.Scripts.PlayerController player;
    public BaseCameraController baseCamera;
    public LayerMask ignoreLayerMask;
    public int skipFrameCameraCount;
    public float currentVerticalValue;
    public float currentCameraDistance;
    public float minDistance = 0.35f;
    public float targetHeight = 1.35f;

    public void Initialize(ExposureUnnoticed2.Object3D.Player.Scripts.PlayerController p, BaseCameraController b) {
        player = p;
        baseCamera = b;
        if(p) {
            cameraTarget = p.transform;
            Yaw = p.Locomotion ? p.Locomotion.Yaw : p.transform.eulerAngles.y;
            Pitch = p.Locomotion ? p.Locomotion.Pitch : 0f;
        }
    }

    public void OnStart() { if(player) Initialize(player, baseCamera); }
    public void OnDestroy() { }

    public void OnChangeThirdPersonView() {
        if(player && player.Locomotion) {
            Yaw = player.Locomotion.Yaw;
            Pitch = Mathf.Clamp(player.Locomotion.Pitch, -35f, 60f);
        }
        currentCameraDistance = cameraMaxDistance;
    }

    public void OnCompleteTransitionStageEvent() { }
    public void ResetToPlayerDirect() {
        if(player && player.Locomotion) {
            Yaw = player.Locomotion.Yaw;
            Pitch = 0f;
        }
    }

    public float CalcCameraDistance(Vector3 origin, Quaternion rot, float maxDist) {
        float dist = maxDist;
        if(Physics.SphereCast(origin, 0.12f, rot * Vector3.back, out var hit, maxDist, ~ignoreLayerMask, QueryTriggerInteraction.Ignore)) {
            dist = Mathf.Max(minDistance, hit.distance - 0.05f);
        }
        currentCameraDistance = dist;
        return dist;
    }

    public void OnLateUpdate() {
        if(!player) player = ExposureUnnoticed2.Object3D.Player.Scripts.PlayerController.Instance;
        if(!player) return;
        if(!cameraTarget) cameraTarget = player.transform;
        if(player.Locomotion) {
            // Follow the player's view direction unless the controller holds its own yaw/pitch offset.
            Yaw = player.Locomotion.Yaw;
            Pitch = Mathf.Clamp(player.Locomotion.Pitch, -35f, 60f);
        }
        var cam = baseCamera ? baseCamera.Cam : null;
        if(!cam) return;
        Vector3 origin = cameraTarget.position + Vector3.up * targetHeight;
        Quaternion rot = Quaternion.Euler(Pitch, Yaw, 0f);
        float dist = CalcCameraDistance(origin, rot, cameraMaxDistance);
        Vector3 desired = origin + rot * new Vector3(0f, 0f, -dist);
        cam.transform.position = desired;
        cam.transform.rotation = rot;
    }
}
}
