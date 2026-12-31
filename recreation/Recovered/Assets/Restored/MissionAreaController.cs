using UnityEngine;
using ExposureUnnoticed2.Object3D.Player.Scripts;

namespace ExposureUnnoticed2.Scripts.InGame {
// Native MissionAreaController: trigger volume tagged with MissionAreaType; notifies MissionAreaManager when the
// player enters and advances the matching mission objective.
public class MissionAreaController : MonoBehaviour {
    public int AreaType {get; set;}
    public bool PlayerInside {get; private set;}
    public string MissionName;
    public float ProgressPerSecond = 1f;

    bool IsPlayer(Collider other) => other && other.GetComponentInParent<PlayerController>() != null;

    void OnTriggerEnter(Collider other) {
        if(!IsPlayer(other)) return;
        PlayerInside = true;
        var mgr = MissionAreaManager.Instance;
        if(mgr) mgr.OnPlayerEnterArea(this);
    }

    void OnTriggerStay(Collider other) {
        if(!PlayerInside || !IsPlayer(other)) return;
        if(ProgressPerSecond > 0f && !string.IsNullOrEmpty(MissionName)) {
            var mm = ExposureUnnoticed2.Scripts.Mission.MissionManager.Instance;
            if(mm) mm.Advance(MissionName, ProgressPerSecond * Time.deltaTime);
        }
    }

    void OnTriggerExit(Collider other) {
        if(!IsPlayer(other)) return;
        PlayerInside = false;
        var mgr = MissionAreaManager.Instance;
        if(mgr) mgr.OnPlayerExitArea(this);
    }
}
}
