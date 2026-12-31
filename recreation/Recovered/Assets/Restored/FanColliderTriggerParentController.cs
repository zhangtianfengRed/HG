using UnityEngine;

namespace ExposureUnnoticed2.Scripts.InGame.Util {
public class FanColliderTriggerParentController : MonoBehaviour {
    public ColliderTriggerController sphere;
    public ColliderTriggerController box1;
    public ColliderTriggerController box2;
    public bool IsInAnyArea => (sphere && sphere.IsInArea) || (box1 && box1.IsInArea) || (box2 && box2.IsInArea);
}
}
