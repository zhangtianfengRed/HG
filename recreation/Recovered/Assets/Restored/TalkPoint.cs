using UnityEngine;

namespace ExposureUnnoticed2.Object3D.ScenePlops.TalkPoint {
public class TalkPoint : MonoBehaviour {
    public Transform Talk1Point;
    public Transform Talk2Point;
    public Transform GetPoint(int index) => index == 1 && Talk2Point ? Talk2Point : Talk1Point;
}
}
