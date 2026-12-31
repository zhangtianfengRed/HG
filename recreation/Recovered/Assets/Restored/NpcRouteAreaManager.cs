using System.Collections.Generic;
using UnityEngine;

namespace ExposureUnnoticed2.Scripts.InGame.MissionArea {
public class NpcRouteAreaManager : MonoBehaviour {
    public static NpcRouteAreaManager Instance {get; private set;}
    public readonly List<NpcRouteAreaController> Areas = new List<NpcRouteAreaController>();

    void Awake() { Instance = this; }
    void OnDestroy() { if(Instance == this) Instance = null; }
    public void Register(NpcRouteAreaController a) { if(a && !Areas.Contains(a)) Areas.Add(a); }
    public void Unregister(NpcRouteAreaController a) { Areas.Remove(a); }
}
}
