using UnityEngine;

// Scene script "Door": door that swings open around its hinge by DoorOpenAngle over `smooth` seconds.
public class Door : MonoBehaviour {
    public float smooth = 2f;
    public float DoorOpenAngle = 85f;
    public Animator txt;
    public bool IsOpen {get; private set;}
    float currentAngle;
    float targetAngle;

    public void Open() { IsOpen = true; targetAngle = DoorOpenAngle; if(txt) txt.SetBool("IsOpen", true); }
    public void Close() { IsOpen = false; targetAngle = 0f; if(txt) txt.SetBool("IsOpen", false); }
    public void Toggle() { if(IsOpen) Close(); else Open(); }

    void Update() {
        if(Mathf.Abs(currentAngle - targetAngle) < 0.01f) return;
        currentAngle = Mathf.Lerp(currentAngle, targetAngle, Time.deltaTime * Mathf.Max(0.01f, smooth));
        var e = transform.localEulerAngles;
        transform.localEulerAngles = new Vector3(e.x, currentAngle, e.z);
    }
}
