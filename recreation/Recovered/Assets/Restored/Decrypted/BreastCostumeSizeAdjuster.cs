using UnityEngine;

namespace ExposureUnnoticed2.Object3D.Player.Scripts.Other {
public class BreastCostumeSizeAdjuster : MonoBehaviour {
    public int bigIndex = -1, smallIndex = -1, integrateIndex = -1, overBigIndex = -1, chikubiIndex = -1, moreBigFixIndex = 11;
    public float addChikubiSizeBlendScale, maxBigOffset, maxSmallOffset, moreBigFixMax = 130f, bigMax = 2500f;
    public bool IsForceFlattenTit {get; set;}
    void OnEnable() { OnChangeBody(); }
    public void OnChangeBody() { }
}
}
