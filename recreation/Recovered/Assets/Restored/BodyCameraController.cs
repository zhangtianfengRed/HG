using UnityEngine;

namespace ExposureUnnoticed2.Object3D.Camera {
// BodyCamera object (scene script id 1646689251). Native BodyCameraController (0x180478680..) places a camera at
// smallOffset / bigOffset / futomomoOffset relative to the player body; its render texture feeds bodyCameraImage.
public class BodyCameraController : MonoBehaviour {
    public Vector3 smallOffset = new Vector3(0f, -1f, -1.34f);
    public Vector3 bigOffset = new Vector3(0f, 1.08f, 1.94f);
    public Vector3 futomomoOffset = new Vector3(0f, 0.15f, 0.25f);
    public float a = 0.15f;
    public float b = 1f;
    public float c = 0.8f;
    public float d = 0.25f;
    public float e = 4.52f;
    public Vector3 initPosition;
    public bool isActiveCamera;
    public RenderTexture Texture {get; private set;}
    UnityEngine.Camera cam;
    Transform player;
    bool isBig = true;

    void Awake() {
        cam = GetComponent<UnityEngine.Camera>();
        if(!Texture) {
            Texture = new RenderTexture(256, 256, 16, RenderTextureFormat.ARGB32);
            Texture.name = "BodyCameraTexture";
        }
        if(cam) {
            cam.targetTexture = Texture;
            cam.enabled = false;
        }
        initPosition = transform.position;
    }

    void OnDestroy() { if(Texture) Texture.Release(); }

    public void OnChangeBody() { isBig = true; }
    public void OnChangeCostumeCosplayEvent() { isBig = false; }
    public void A() { }

    public void SetActiveCamera(bool active) {
        isActiveCamera = active;
        if(cam) cam.enabled = active;
    }

    void Update() {
        if(!isActiveCamera || !cam) return;
        if(!player) {
            var pc = ExposureUnnoticed2.Object3D.Player.Scripts.PlayerController.Instance;
            if(pc) player = pc.transform;
            if(!player) return;
        }
        bool crouch = false;
        float yaw = player.eulerAngles.y;
        var pcc = player.GetComponent<ExposureUnnoticed2.Object3D.Player.Scripts.PlayerController>();
        if(pcc && pcc.Locomotion) {
            crouch = pcc.Locomotion.IsCrouching;
            yaw = pcc.Locomotion.Yaw;
        }
        Quaternion rot = Quaternion.Euler(0f, yaw, 0f);
        Vector3 body = player.position + Vector3.up * (crouch ? 0.55f : 0.95f);
        Vector3 local = crouch ? smallOffset : (isBig ? bigOffset : futomomoOffset);
        // smallOffset looks up from below the body; keep a workable forward-facing framing.
        Vector3 worldOffset = crouch ? new Vector3(0f, -0.1f, -1.0f) : new Vector3(0f, 0.15f, 1.2f);
        cam.transform.position = body + rot * worldOffset;
        cam.transform.rotation = Quaternion.LookRotation((body - cam.transform.position).normalized, Vector3.up);
    }
}
}
