using UnityEngine;
using ExposureUnnoticed2.Object3D.IngameManager;
using ExposureUnnoticed2.Object3D.Player.Scripts;
using ExposureUnnoticed2.Scripts.Save;
using ExposureUnnoticed2.Scripts.Mission;

namespace ExposureUnnoticed2.Scripts.InGame {
// Minimal recovered InGameManager (scene script id -2019309201). Native Start (0x1804b4720) instantiates
// AssetReferencer.Player (+0x348), parents it, calls PlayerController.Initialize (0x1804b5b2c) and warps to the spawn
// point (0x1804b6312). Restored: player bootstrap, save loading/autosave and mission manager bootstrap.
public class InGameManager : MonoBehaviour {
    public static InGameManager Instance {get; private set;}
    public InGameReferencer Referencer {get; private set;}
    public GameObject PlayerObject {get; private set;}
    public PlayerController PlayerController {get; private set;}
    public float autosaveInterval = 15f;
    float autosaveTimer;

    void Awake() {
        Instance = this;
        Referencer = GetComponent<InGameReferencer>();
    }

    static bool AutoSaveEnabled => !Application.isBatchMode;

    void OnDestroy() {
        if(Instance == this) Instance = null;
        if(AutoSaveEnabled && SaveSystem.CurrentSlot >= 0 && PlayerController) SaveSystem.SaveCurrent();
    }

    void Start() {
        MissionManager.Ensure();
        var catalog = AssetReferencer.Catalog;
        if(!catalog || !catalog.Player) {
            Debug.LogWarning("InGameManager: AssetReferencer.Player is not assigned; player not spawned.");
            return;
        }
        Transform spawn = FindSpawn();
        Vector3 pos = spawn ? spawn.position : Vector3.zero;
        Quaternion rot = spawn ? Quaternion.Euler(0f, spawn.eulerAngles.y, 0f) : Quaternion.identity;
        PlayerObject = Instantiate(catalog.Player, pos, rot);
        PlayerObject.name = "Player";
        PlayerController = PlayerObject.GetComponent<PlayerController>();
        if(!PlayerController) PlayerController = PlayerObject.AddComponent<PlayerController>();
        PlayerController.Initialize(spawn);
        if(Referencer) Referencer.BindPlayer(PlayerObject);
        if(SaveSystem.CurrentSlot >= 0) {
            if(SaveSystem.Current == null) SaveSystem.Current = SaveSystem.Load(SaveSystem.CurrentSlot);
            SaveSystem.ApplyToPlayer(PlayerController);
        }
        Debug.Log("InGameManager player spawned at " + PlayerObject.transform.position + " spawn=" + (spawn ? spawn.name : "none"));
    }

    void Update() {
        if(!AutoSaveEnabled || SaveSystem.CurrentSlot < 0 || !PlayerController) return;
        autosaveTimer += Time.unscaledDeltaTime;
        if(autosaveTimer >= autosaveInterval) {
            autosaveTimer = 0f;
            SaveSystem.SaveCurrent();
        }
    }

    void OnApplicationQuit() { if(AutoSaveEnabled && SaveSystem.CurrentSlot >= 0 && PlayerController) SaveSystem.SaveCurrent(); }

    Transform FindSpawn() {
        var portals = FindObjectOfType<PortalManager>();
        if(portals) {
            var p = portals.GetSpawnPoint(10, 0);
            if(p) return p;
            foreach(var portal in portals.Portals) if(portal && portal.SpawnPoint) return portal.SpawnPoint;
        }
        return null;
    }
}
}
