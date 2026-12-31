using System.Collections.Generic;
using UnityEngine;
using ExposureUnnoticed2.Object3D.Player.Scripts;
using ExposureUnnoticed2.Master.Stage;

namespace ExposureUnnoticed2.Object3D.NPC.Script {
// Native NpcManager: npcPrefabs / sightAreaParent / sightAreaPrefab / ExistNpcList / ExistNpcGameObjectDict /
// player / npcSpawnInterval / fixedNpcCount / spawnNum / rCurrentStage. Spawns NPC prefabs with sight areas and
// keeps the list updated; full NPC state machine (NpcController states) remains simplified.
public class NpcManager : MonoBehaviour {
    public static NpcManager Instance {get; private set;}
    public GameObject[] npcPrefabs;
    public Transform sightAreaParent;
    public GameObject sightAreaPrefab;
    public readonly List<NpcController> ExistNpcList = new List<NpcController>();
    public readonly Dictionary<int, GameObject> ExistNpcGameObjectDict = new Dictionary<int, GameObject>();
    public PlayerController player;
    public bool IsActivationSlow {get; private set;}
    public bool IsActivationBaretaSlow {get; private set;}
    public bool IsMaxStrangeSomeOne {get; private set;}
    public bool IsRiseStrangeInCameraSomeOne {get; private set;}
    public bool IsRiseStrange {get; private set;}
    public bool IsSomeOnePlayerFoundAndVisibleInCameraSomeOne {get; private set;}
    public bool IsSomeOnePlayerFound {get; private set;}
    public bool IsWatchingStranger {get; private set;}
    public float MaxWatchingNpcStrangeness {get; private set;}
    public bool initialized;
    public bool isLoadedData;
    public int fixedNpcCount = 3;
    public int spawnNum;
    public MStageRecord rCurrentStage;
    public int maxNpc = 8;
    float nextSpawnTime;

    void Awake() { Instance = this; }
    void OnDestroy() { if(Instance == this) Instance = null; }

    public void Initialize(PlayerController pc) {
        player = pc;
        if(initialized) return;
        initialized = true;
        var stage = ExposureUnnoticed2.Scripts.InGame.StageController.Instance;
        if(stage) rCurrentStage = stage.CurrentStageRecord;
        int count = fixedNpcCount;
        if(rCurrentStage) count = Mathf.Max(count, Mathf.Min(maxNpc, rCurrentStage.NpcNum));
        spawnNum = 0;
        for(int i = 0; i < count; i++) SpawnNpc(i);
    }

    public NpcController SpawnNpc(int index, Vector3? position = null) {
        if(npcPrefabs == null || npcPrefabs.Length == 0) return null;
        var prefab = npcPrefabs[index % npcPrefabs.Length];
        if(!prefab) return null;
        Vector3 pos = position ?? PickSpawnPosition(index);
        var go = Instantiate(prefab, pos, Quaternion.Euler(0f, Random.Range(0f, 360f), 0f), transform);
        go.name = "Npc_" + index;
        var npc = go.GetComponent<NpcController>();
        if(!npc) npc = go.AddComponent<NpcController>();
        npc.Initialize(index);
        ExistNpcList.Add(npc);
        ExistNpcGameObjectDict[index] = go;
        spawnNum++;
        if(sightAreaPrefab && sightAreaParent) {
            var area = Instantiate(sightAreaPrefab, pos, Quaternion.identity, sightAreaParent);
            area.SetActive(true);
        }
        return npc;
    }

    Vector3 PickSpawnPosition(int index) {
        var routes = FindObjectsOfType<ExposureUnnoticed2.Object3D.RoutePoint.RoutePoint>();
        if(routes != null && routes.Length > 0) {
            var rp = routes[(index * 7 + 3) % routes.Length];
            if(rp) return rp.transform.position + new Vector3(0.6f, 0f, 0.6f);
        }
        Vector3 origin = player ? player.transform.position : transform.position;
        float angle = index * 2.399f;
        return origin + new Vector3(Mathf.Cos(angle), 0f, Mathf.Sin(angle)) * 5f;
    }

    public int NpcCount => ExistNpcList.Count;

    void Update() {
        if(!initialized) return;
        IsRiseStrange = false;
        IsMaxStrangeSomeOne = false;
        foreach(var npc in ExistNpcList) {
            if(!npc) continue;
            if(npc.IsRiseStrangeness) { IsRiseStrange = true; IsSomeOnePlayerFound = true; }
            if(npc.PlayerDistance < 3f) IsMaxStrangeSomeOne = true;
        }
    }
}
}
