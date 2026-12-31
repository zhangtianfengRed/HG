using UnityEngine;

namespace ExposureUnnoticed2.ObjectUI.BlurCanvas {
// Native BlurSourceAttacher: marks a UI graphic as a blur source for the blur canvas overlay.
public class BlurSourceAttacher : MonoBehaviour {
    public bool isSource = true;
    void OnEnable() { var c = GetComponentInParent<BlurCanvasController>(); if(c && isSource) c.SetBlur(true); }
}
}
