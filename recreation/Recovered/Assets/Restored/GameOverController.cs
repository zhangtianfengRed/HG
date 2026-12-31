using UnityEngine;
using ExposureUnnoticed2.Object3D.Camera;

namespace ExposureUnnoticed2.Scripts.InGame {
// Native GameOverController: when mental reaches zero the camera moves up and the player looks at the camera.
public class GameOverController : MonoBehaviour {
    public float blend1;
    public Transform initCameraTransform;
    public Transform cameraUpTransform;
    public Transform playerLookAtTransform;
    public Animator mentalRedLightAnimator;
    public int currentState; // 0 none, 1 starting, 2 active
    public Animator animator;
    float startTime;

    public void Begin() {
        if(currentState != 0) return;
        currentState = 1;
        startTime = Time.time;
        if(animator) animator.SetTrigger("GameOver");
        if(mentalRedLightAnimator) mentalRedLightAnimator.SetBool("IsRedLight", true);
        var cam = BaseCameraController.Instance;
        if(cam) {
            cam.IsLockCamera = true;
            initCameraTransform = cam.transform;
        }
    }

    public void End() {
        currentState = 0;
        blend1 = 0f;
        var cam = BaseCameraController.Instance;
        if(cam) cam.IsLockCamera = false;
        if(mentalRedLightAnimator) mentalRedLightAnimator.SetBool("IsRedLight", false);
    }

    void LateUpdate() {
        if(currentState == 0) return;
        blend1 = Mathf.MoveTowards(blend1, 1f, Time.deltaTime * 0.6f);
        var cam = BaseCameraController.Instance;
        if(cam && cam.Cam && cameraUpTransform) {
            cam.Cam.transform.position = Vector3.Lerp(cam.Cam.transform.position, cameraUpTransform.position, blend1 * 0.05f + Time.deltaTime);
            cam.Cam.transform.rotation = Quaternion.Slerp(cam.Cam.transform.rotation, cameraUpTransform.rotation, blend1 * 0.05f + Time.deltaTime);
        }
        if(blend1 >= 1f && currentState == 1) currentState = 2;
    }
}
}
