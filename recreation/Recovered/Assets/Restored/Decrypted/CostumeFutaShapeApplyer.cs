using UnityEngine;
using ExposureUnnoticed2.Scripts.Base;

namespace ExposureUnnoticed2.Object3D.Player.Scripts.Costume {
public class CostumeFutaShapeApplyer : MonoBehaviour {
    public int futaShapeKeyIndex = 1;
    public int activeShapeSmallWeight = 70;
    public int activeShapeBigWeight = 170;
    public SkinnedMeshRenderer meshRenderer;
    public SmoothFloat weight = new SmoothFloat(0f);
    public float old;

    void Start() { if(!meshRenderer) meshRenderer = GetComponent<SkinnedMeshRenderer>(); }
    void Update() {
        if(!meshRenderer || !meshRenderer.sharedMesh) return;
        if(futaShapeKeyIndex < 0 || futaShapeKeyIndex >= meshRenderer.sharedMesh.blendShapeCount) return;
        float w = weight.Update(Time.deltaTime);
        if(!Mathf.Approximately(w, old)) {
            meshRenderer.SetBlendShapeWeight(futaShapeKeyIndex, w);
            old = w;
        }
    }
}
}
