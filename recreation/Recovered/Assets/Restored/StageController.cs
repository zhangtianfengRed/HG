using UnityEngine;
using ExposureUnnoticed2.Master.Stage;
using ExposureUnnoticed2.Scripts.Sound;
using ExposureUnnoticed2.Object3D.ScenePlops.Window;
using ExposureUnnoticed2.Object3D.Light;
using ExposureUnnoticed2.Object3D.NpcCar;
using ExposureUnnoticed2.Scripts.Tools;

namespace ExposureUnnoticed2.Scripts.InGame {
// Level object (scene script id 1387116648). Native StageController fields (StageType, Terrain, baseRouteBuilder,
// bgmController, daytime/night settings+lights, reflectionProbeManager, wallFogControllers, talkNpcManager,
// npcCarManager, sit/stand/pinpon npc managers, lightmapChanger, mirrors, Item/PlayerRandomPositionManager, PortalManager).
// Restored: stage record lookup + time-of-day environment switch + BGM/light/window/streetlight/npc-car updates.
public class StageController : MonoBehaviour {
    public static StageController Instance {get; private set;}
    [field: SerializeField] public int StageType {get; private set;}
    [field: SerializeField] public Terrain Terrain {get; private set;}
    public MonoBehaviour baseRouteBuilder;
    public BgmController bgmController;
    public MonoBehaviour daytimeSetting;
    public MonoBehaviour nightSetting;
    public GameObject daytimeLight;
    public GameObject nightLight;
    public ReflectionProbeManager reflectionProbeManager;
    public MonoBehaviour[] wallFogControllers;
    public MonoBehaviour talkNpcManager;
    public NpcCarManager npcCarManager;
    public MonoBehaviour sitNpcManager;
    public MonoBehaviour standNpcManager;
    public MonoBehaviour pinponNpcManager;
    public MonoBehaviour conbiniController;
    public MonoBehaviour toiletManager;
    public MonoBehaviour elevatorController;
    public Corevale_SwapLightmap lightmapChanger;
    public GameObject[] mirrors;
    public StageRandomPositionManager ItemRandomPositionManager;
    public StageRandomPositionManager PlayerRandomPositionManager;
    public PortalManager PortalManager;
    public bool isAlreadyInit;
    public MStageRecord CurrentStageRecord {get; private set;}
    public bool IsNight {get; private set;}

    void Awake() {
        Instance = this;
        var catalog = ExposureUnnoticed2.Object3D.IngameManager.AssetReferencer.Catalog;
        if(catalog && catalog.MStage) {
            try { CurrentStageRecord = catalog.MStage.Get(StageType); } catch { CurrentStageRecord = null; }
        }
        if(!PortalManager) PortalManager = FindObjectOfType<PortalManager>();
        isAlreadyInit = true;
    }

    void OnDestroy() { if(Instance == this) Instance = null; }

    public void SetNight(bool night) {
        if(IsNight!=night)
            foreach(var machine in FindObjectsOfType<ExposureUnnoticed2.Object3D.ScenePlops.BuyMachine.BuyMachineController>(true)) machine.OnChangeTime();
        IsNight = night;
        ApplyEnvironment();
    }

    public void ApplyEnvironment() {
        bool night = IsNight;
        if(daytimeLight) daytimeLight.SetActive(!night);
        if(nightLight) nightLight.SetActive(night);
        if(bgmController) {
            bgmController.IsNight = night;
            bgmController.ChangeBgm(night ? bgmController.nightBgm : bgmController.daytimeBgm);
        }
        if(reflectionProbeManager) reflectionProbeManager.SetNight(night);
        if(npcCarManager) npcCarManager.IsNight = night;
        foreach(var w in FindObjectsOfType<WindowMaterialController>()) w.SetNight(night);
        foreach(var l in FindObjectsOfType<StreetLightController>()) l.ApplyNight(night);
        foreach(var fog in FindObjectsOfType<ExposureUnnoticed2.Object3D.ScenePlops.ConbiniBoxFog.BoxFogController>()) fog.SetNightBlend(night ? 1f : 0f);
        if(lightmapChanger) lightmapChanger.Apply(night);
    }

    public void OnChangeTime(bool night) { SetNight(night); }
    public void OnChangeStage() { ApplyEnvironment(); }
}
}


