using UnityEngine;

namespace ExposureUnnoticed2.Scripts.Tools {
// Native Corevale_SwapLightmap: swaps baked lightmaps / dir / shadowmask / lightprobe arrays (day vs night).
public class Corevale_SwapLightmap : MonoBehaviour {
    public Texture2D[] lightMap;
    public Texture2D[] dir;
    public Texture2D[] shadowMask;
    public Texture2D[] lightProbe;
    public Texture2D[][] nightLightMap;
    public int currentSet;

    public void Apply(bool night) {
        int set = night ? 1 : 0;
        if(set == currentSet) return;
        currentSet = set;
        // Only the first (day) lightmap set is recovered from the scene serialization; night set is left untouched.
        if(!night && lightMap != null && lightMap.Length > 0) {
            var data = LightmapSettings.lightmaps;
            for(int i = 0; i < lightMap.Length && i < data.Length; i++) {
                if(lightMap[i]) data[i].lightmapColor = lightMap[i];
            }
            LightmapSettings.lightmaps = data;
        }
    }
}
}
