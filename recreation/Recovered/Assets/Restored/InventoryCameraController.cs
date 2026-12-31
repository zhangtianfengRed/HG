using UnityEngine;

namespace ExposureUnnoticed2.Object3D.Camera {
// Camera object used for the inventory/closet view (scene script id 1823406264). Native InventoryCameraController
// (0x18047bca0..) orbits cameraTarget with its own Yaw/Pitch, cameraMaxDistance and closet-mode switch.
public class InventoryCameraController : MonoBehaviour {
    public const float CameraMaxDistance = 1.4f;
    public float cameraMaxDistance = CameraMaxDistance;
    public float Yaw {get; set;}
    public float Pitch {get; set;}
    public Transform cameraTarget;
    public LayerMask layerMask;
    public bool isClosetMode;
    public float currentVerticalValue;
    public float currentFarValue;
    public float currentCameraDistance;
    public int isFirstUpdate;
    public ExposureUnnoticed2.Object3D.Player.Scripts.PlayerController player;
    public BaseCameraController baseCamera;
    public float targetHeight = 1.0f;

    public void Initialize(ExposureUnnoticed2.Object3D.Player.Scripts.PlayerController p, BaseCameraController b) {
        player = p;
        baseCamera = b;
        if(p) {
            cameraTarget = p.transform;
            Yaw = p.Locomotion ? p.Locomotion.Yaw : 0f;
            Pitch = 12f;
        }
        isFirstUpdate = 1;
        currentCameraDistance = cameraMaxDistance;
    }

    public void OnActiveCamera(bool active) {
        if(active) {
            if(player) {
                Yaw = player.Locomotion ? player.Locomotion.Yaw : Yaw;
                Pitch = 12f;
            }
            isFirstUpdate = 1;
        }
    }

    public void SetClosetMode(bool closet) { isClosetMode = closet; }

    public void SetTransform(float yaw, float pitch) { Yaw = yaw; Pitch = Mathf.Clamp(pitch, -30f, 70f); }

    public float CalcCameraDistance(Vector3 origin, Quaternion rot, float maxDist) {
        float dist = maxDist;
        if(Physics.SphereCast(origin, 0.1f, rot * Vector3.back, out var hit, maxDist, ~layerMask, QueryTriggerInteraction.Ignore)) {
            dist = Mathf.Max(0.3f, hit.distance - 0.05f);
        }
        currentCameraDistance = dist;
        return dist;
    }

    public void OnLateUpdate() {
        if(!player) player = ExposureUnnoticed2.Object3D.Player.Scripts.PlayerController.Instance;
        if(!player) return;
        if(!cameraTarget) cameraTarget = player.transform;
        // Mouse look while inventory is open (legacy Input Manager axes).
        if(!ExposureUnnoticed2.Object3D.Player.Scripts.PlayerLocomotion.TestMode) {
            Yaw += Input.GetAxisRaw("Mouse X") * 2.2f;
            Pitch = Mathf.Clamp(Pitch - Input.GetAxisRaw("Mouse Y") * 2.2f, -30f, 70f);
        }
        var cam = baseCamera ? baseCamera.Cam : null;
        if(!cam) return;
        Vector3 origin = cameraTarget.position + Vector3.up * (isClosetMode ? 0.6f : targetHeight);
        Quaternion rot = Quaternion.Euler(Pitch, Yaw, 0f);
        float dist = CalcCameraDistance(origin, rot, cameraMaxDistance);
        cam.transform.position = origin + rot * new Vector3(0f, 0f, -dist);
        cam.transform.rotation = rot;
        isFirstUpdate = 0;
    }
}
}
