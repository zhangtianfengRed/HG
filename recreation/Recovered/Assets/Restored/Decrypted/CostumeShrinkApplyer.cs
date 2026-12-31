using UnityEngine;

namespace ExposureUnnoticed2.Object3D.Player.Scripts.Costume {
public class CostumeShrinkApplyer : MonoBehaviour {
    public int indexToeFoot;
    public int indexAnkleLowerFootKnee;
    public SkinnedMeshRenderer mesh;

    void Awake() { if(!mesh) mesh = GetComponent<SkinnedMeshRenderer>(); }
    void OnEnable() { OnChange(); }
    public void OnChange() { if(!mesh) return; if(indexToeFoot >= 0 && mesh.sharedMesh && indexToeFoot < mesh.sharedMesh.blendShapeCount) mesh.SetBlendShapeWeight(indexToeFoot, 0f); }
}
}
