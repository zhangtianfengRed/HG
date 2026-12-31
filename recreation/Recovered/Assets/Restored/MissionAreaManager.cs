using System.Collections.Generic;
using UnityEngine;

namespace ExposureUnnoticed2.Scripts.InGame {
// Native MissionAreaManager: registry of MissionAreaController areas and player entry events.
public class MissionAreaManager : MonoBehaviour {
    public static MissionAreaManager Instance {get; private set;}
    public readonly List<MissionAreaController> Areas = new List<MissionAreaController>();
    public MissionAreaController CurrentArea {get; private set;}

    void Awake() { Instance = this; }
    void OnDestroy() { if(Instance == this) Instance = null; }

    public void Register(MissionAreaController area) { if(area && !Areas.Contains(area)) Areas.Add(area); }
    public void OnPlayerEnterArea(MissionAreaController area) { CurrentArea = area; }
    public void OnPlayerExitArea(MissionAreaController area) { if(CurrentArea == area) CurrentArea = null; }
}
}
