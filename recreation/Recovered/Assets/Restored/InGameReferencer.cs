using UnityEngine;
using ExposureUnnoticed2.Object3D.IngameManager;
using ExposureUnnoticed2.Object3D.NPC.Script;
using ExposureUnnoticed2.Object3D.UIPlayer;
using ExposureUnnoticed2.Object3D.Player.Scripts;
using ExposureUnnoticed2.Object3D.Camera;
using ExposureUnnoticed2.Scripts.Sound;

namespace ExposureUnnoticed2.Scripts.InGame {
// Scene component on the InGameManager object (script id 2045430597). Field names follow the serialized scene data
// (auto-property backing fields <Name>k__BackingField are kept via [field: SerializeField]).
public class InGameReferencer : MonoBehaviour {
    public static InGameReferencer Instance {get; private set;}
    public InGameManager inGameManager;
    [field: SerializeField] public InGameUiManager InGameUiManager {get; private set;}
    [field: SerializeField] public GameObject Player {get; private set;}
    [field: SerializeField] public BaseCameraController BaseCameraController {get; private set;}
    [field: SerializeField] public TPCameraController TpCameraController {get; private set;}
    [field: SerializeField] public InventoryCameraController InventoryCameraController {get; private set;}
    [field: SerializeField] public NpcManager NpcManager {get; private set;}
    [field: SerializeField] public GameOverController GameOverController {get; private set;}
    [field: SerializeField] public SlowAssistManager SlowAssistManager {get; private set;}
    [field: SerializeField] public UiPlayerController UiPlayerController {get; private set;}
    [field: SerializeField] public UiOptionApplyer UiOptionApplyer {get; private set;}
    [field: SerializeField] public InGameGraphicsOptionApplyer InGameGraphicsOptionApplyer {get; private set;}
    [field: SerializeField] public FaceCameraController FaceCameraController {get; private set;}
    [field: SerializeField] public GameObject SelfCameraParent {get; private set;}
    [field: SerializeField]     public GameObject BodyCameraObject {get; private set;}
    [field: SerializeField] public VolumeController GlobalVolume {get; private set;}
    [field: SerializeField] public AkilliMum.Standard.Mirror.MirrorManager MirrorManager {get; set;}

    void Awake() {
        Instance = this;
        if(!inGameManager) inGameManager = GetComponent<InGameManager>();
        if(!GlobalVolume) GlobalVolume = FindObjectOfType<VolumeController>();
        if(!MirrorManager) MirrorManager = FindObjectOfType<AkilliMum.Standard.Mirror.MirrorManager>();
    }

    void OnDestroy() { if(Instance == this) Instance = null; }

    public void BindPlayer(GameObject player) {
        Player = player;
        if(!player) return;
        var pc = player.GetComponent<PlayerController>();
        if(!pc) return;
        if(BaseCameraController) {
            BaseCameraController.thirdPersonCamera = TpCameraController;
            BaseCameraController.inventoryCameraController = InventoryCameraController;
            BaseCameraController.Initialize(pc, TpCameraController, pc.FirstPersonCamera, InventoryCameraController);
        }
        if(UiPlayerController) {
            UiPlayerController.Initialize();
            UiPlayerController.BindPlayer(player);
        }
        if(NpcManager) NpcManager.Initialize(pc);
        if(InGameUiManager) {
            InGameUiManager.player = pc;
            InGameUiManager.Initialize();
        }
        if(FaceCameraController) FaceCameraController.Initialize(player.transform);
        var bgm = BgmController.Instance ? BgmController.Instance : FindObjectOfType<BgmController>();
        if(bgm) bgm.Initialize();
    }
}
}
