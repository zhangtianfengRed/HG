using UnityEngine;

namespace ExposureUnnoticed2.Scripts.InGame {
// Native ReflectionProbeManager: toggles realtime reflection probes by time of day.
public class ReflectionProbeManager : MonoBehaviour {
    public ReflectionProbe[] probes;
    public bool IsNight {get; private set;}

    void Awake() { if(probes == null || probes.Length == 0) probes = FindObjectsOfType<ReflectionProbe>(); }
    public void SetNight(bool night) { IsNight = night; }
    public void SetRealtime(bool enabled) {
        if(probes == null) return;
        foreach(var p in probes) if(p) p.RenderProbe();
    }
}
}
