using UnityEngine;

namespace ExposureUnnoticed2.Scripts.InGame.Util {
// Native ColliderTriggerController: tracks whether a target collider is inside / penetrates this trigger collider.
public class ColliderTriggerController : MonoBehaviour {
    public bool IsInArea {get; private set;}
    public float PenetrateDist {get; private set;}
    public Collider collider;
    public bool isCalcPenetrate;
    public Collider targetCollider;

    void Awake() { if(!collider) collider = GetComponent<Collider>(); }

    void OnTriggerEnter(Collider other) {
        if(other == targetCollider || (other && other.GetComponentInParent<ExposureUnnoticed2.Object3D.Player.Scripts.PlayerController>())) {
            IsInArea = true;
            if(!targetCollider) targetCollider = other;
        }
    }

    void OnTriggerExit(Collider other) {
        if(other == targetCollider) { IsInArea = false; targetCollider = null; }
    }

    void Update() {
        if(!isCalcPenetrate || !collider || !targetCollider) return;
        var closest = collider.ClosestPoint(targetCollider.bounds.center);
        PenetrateDist = Vector3.Distance(closest, targetCollider.bounds.center);
    }
}
}
