using UnityEngine;
namespace ExposureUnnoticed2.Object3D.Player.Scripts.Costume {
public class CosplayController : MonoBehaviour {
    public GameObject[] parts;
    public void SetActiveParts(int index,bool active) => parts[index].SetActive(active);
    public bool IsActiveParts(int index) => parts[index].activeInHierarchy;
}
}
