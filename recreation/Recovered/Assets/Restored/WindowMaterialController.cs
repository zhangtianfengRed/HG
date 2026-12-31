using UnityEngine;

namespace ExposureUnnoticed2.Object3D.ScenePlops.Window {
// Native WindowMaterialController: swaps daytimeMaterial / nightMaterial on renderer targets when time of day changes.
public class WindowMaterialController : MonoBehaviour {
    public Material daytimeMaterial;
    public Material nightMaterial;
    public Renderer[] target;
    public int targetIndex = 7;
    public bool IsNight {get; private set;}

    public void SetNight(bool night) {
        IsNight = night;
        var mat = night ? nightMaterial : daytimeMaterial;
        if(target == null) return;
        foreach(var r in target) {
            if(!r) continue;
            var mats = r.sharedMaterials;
            if(targetIndex >= 0 && targetIndex < mats.Length) {
                mats[targetIndex] = mat;
                r.sharedMaterials = mats;
            } else if(mats.Length > 0) {
                for(int i = 0; i < mats.Length; i++) mats[i] = mat;
                r.sharedMaterials = mats;
            }
        }
    }
}
}
