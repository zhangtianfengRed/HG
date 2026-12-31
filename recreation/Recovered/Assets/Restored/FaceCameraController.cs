using UnityEngine;

namespace ExposureUnnoticed2.Object3D.Camera {
// FaceCamera object (scene script id -1422117798 sibling). Native FaceCameraController (0x180478e60..) positions a
// dedicated camera in front of the player's face; its render texture feeds InGameUiManager.faceCameraImage.
public class FaceCameraController : MonoBehaviour {
    public Transform player;
    public bool isFaceCamera = true;
    public Vector3 offset;
    public UnityEngine.Camera camera;
    public float initRectHeight;
    public float offsetY;
    public float rectScale = 1f;
    public Vector3 currentOffset;
    public RenderTexture Texture {get; private set;}
    public float faceDistance = 0.55f;

    void Awake() {
        camera = GetComponent<UnityEngine.Camera>();
        if(!Texture) {
            Texture = new RenderTexture(256, 256, 16, RenderTextureFormat.ARGB32);
            Texture.name = "FaceCameraTexture";
        }
        if(camera) {
            camera.targetTexture = Texture;
            camera.enabled = isFaceCamera;
            initRectHeight = 0.35f;
        }
    }

    public void Initialize(Transform target) {
        player = target;
        if(!camera) camera = GetComponent<UnityEngine.Camera>();
        if(camera) {
            camera.enabled = isFaceCamera;
            if(!camera.targetTexture) camera.targetTexture = Texture;
        }
    }

    public void SetActive(bool active) {
        isFaceCamera = active;
        if(camera) camera.enabled = active;
    }

    public void OnLateUpdate() {
        if(!isFaceCamera || !camera) return;
        if(!player) {
            var pc = ExposureUnnoticed2.Object3D.Player.Scripts.PlayerController.Instance;
            if(pc) player = pc.transform;
            if(!player) return;
        }
        float eye = 1.45f;
        var pc2 = player.GetComponent<ExposureUnnoticed2.Object3D.Player.Scripts.PlayerController>();
        if(pc2) eye = pc2.EyeHeight;
        Vector3 head = player.position + Vector3.up * (eye + 0.04f);
        currentOffset = Vector3.Lerp(currentOffset, offset, Time.deltaTime * 8f);
        Vector3 pos = head + player.forward * faceDistance + player.right * 0.10f + currentOffset;
        camera.transform.position = pos;
        camera.transform.rotation = Quaternion.LookRotation((head - pos).normalized, Vector3.up);
    }

    void LateUpdate() { OnLateUpdate(); }
}
}
