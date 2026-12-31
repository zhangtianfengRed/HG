using UnityEngine;

namespace ExposureUnnoticed2.Object3D.Player.Scripts {
// Marker/reference holder on the Manustia avatar object (guid 878370cc31512eca4d42a4f6a0d7a0f3).
public class PlayerAvatarObjectReferencer : MonoBehaviour {
    public GameObject[] Costumes;
    public GameObject CosplayParent, BottleWater, Coat;
    public Costume.CosplayController[] CosplayControllers;
    public Animator Animator {get; private set;}
    void Awake() { Animator = GetComponent<Animator>(); }
}
}



