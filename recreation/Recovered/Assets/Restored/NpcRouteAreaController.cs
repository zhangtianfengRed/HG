using UnityEngine;

namespace ExposureUnnoticed2.Scripts.InGame.MissionArea {
// Native NpcRouteAreaController: volume linking NPC route points to an area (registers with NpcRouteAreaManager).
public class NpcRouteAreaController : MonoBehaviour {
    public NpcRouteAreaManager Manager {get; private set;}
    public int areaId;

    void Start() {
        Manager = FindObjectOfType<NpcRouteAreaManager>();
        if(Manager) Manager.Register(this);
    }

    void OnDestroy() { if(Manager) Manager.Unregister(this); }
}
}
