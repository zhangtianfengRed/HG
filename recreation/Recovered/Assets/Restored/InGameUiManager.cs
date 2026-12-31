using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.UI;
using Common.CommonUI.CommonGauge;
using ExposureUnnoticed2.Object3D.IngameManager;
using ExposureUnnoticed2.Object3D.UIPlayer;
using ExposureUnnoticed2.ObjectUI.InteractPanel;
using ExposureUnnoticed2.ObjectUI.InGame;
using ExposureUnnoticed2.ObjectUI.InGame.Compass;
using ExposureUnnoticed2.ObjectUI.InGame.HeatBeatPanel;
using ExposureUnnoticed2.ObjectUI.InGame.LifePanel;
using ExposureUnnoticed2.ObjectUI.InGame.MessagePanel;
using ExposureUnnoticed2.ObjectUI.InGame.MissionPanel;
using ExposureUnnoticed2.ObjectUI.InGame.MotionSpeedPanel;
using ExposureUnnoticed2.ObjectUI.InGame.NpcDirectIconPanel;
using ExposureUnnoticed2.ObjectUI.InGame.RingMenu;
using ExposureUnnoticed2.ObjectUI.InGame.TempUnlockPanel;
using ExposureUnnoticed2.ObjectUI.InGame.VIbeStatePanel;
using ExposureUnnoticed2.ObjectUI.CurrentRpPanel;
using ExposureUnnoticed2.Scripts.Mission;
using ExposureUnnoticed2.Scripts.InGame;
using ExposureUnnoticed2.Object3D.Player.Scripts;
using ExposureUnnoticed2.Object3D.InteractArea;
using ExposureUnnoticed2.Object3D.Camera;
using ExposureUnnoticed2.Object3D.NPC.Script;

namespace ExposureUnnoticed2.Object3D.IngameManager {
// Native InGameUiManager (0x180470e80 InitializeBeforePlayer / 0x180470fb0 Initialize / 0x180471e90 OnLateUpdate):
// binds the HUD panels to the player and updates gauges/texts/compass/interact prompt every frame.
public class InGameUiManager : MonoBehaviour {
    public static InGameUiManager Instance {get; private set;}
    public bool IsOpenFade {get; private set;}
    public bool IsOpenSomeCancelInputUi {get; private set;}
    public bool isOpenSomeAllowInputUi {get; private set;}
    public bool IsForceDeActive {get; private set;}
    public GaugeView staminaGauge;
    public GaugeFillView ecstasyGauge;
    public GaugeView mentalGauge;
    public GaugeView moistureGauge;
    public Animator mentalGaugeAnimator;
    public Image moistureIcon;
    public InteractPanelView interactPanelView;
    public HeartRatePanelView heartRatePanelView;
    public MessagePanelView messagePanelView;
    public MissionPanelView missionPanelView;
    public TempUnlockPanelView tempUnlockPanelView;
    public CompassView compassView;
    public RingMenuParentView RingMenuParentView;
    public NpcDirectionPanelView npcDirectionPanelView;
    public TextMeshProUGUI rpBonusText;
    public TextMeshProUGUI bareyasusaText;
    public Image BlindVignette;
    public Transform middleCloneLayer;
    public Transform frontLayer;
    public Transform BackLayer;
    public CanvasGroup middleCloneCanvasGroup;
    public GameObject statusInfoObject;
    public GameObject faceCameraObject;
    public Image ecstasyHeartIcon;
    public MotionSpeedPanelView motionSpeedPanelView;
    public WalkSpeedPanelView walkSpeedPanelView;
    public Image invisibleVignette;
    public GameObject CurrentRpApart;
    public GameObject CurrentRpOtherMap;
    public Animator StaminaGaugeAnimator;
    public VibeStatePanelView vibeStatePanelView;
    public IngameUiManualView ingameUiManualView;
    public GameObject sexManualParent;
    public GameObject nomalManualParent;
    public RawImage faceCameraImage;
    public RawImage bodyCameraImage;
    public Ricimi.Gradient rpBonusGradeImage;
    public GameObject NoMissionAchieveIcon;
    public GameObject shortcutSlotParent;
    public GameObject shortcutSlotParent2;
    public PlayerController player;
    public UiPlayerController uiPlayerController;
    public FaceCameraController faceCameraController;
    public BodyCameraController bodyCameraController;
    public LifePanelView lifePanelView;
    public CurrentRpPanelView currentRpPanelView;
    public GameOverController gameOverController;
    public SlowAssistManager slowAssistManager;
    public InteractAreaController currentInteractArea;
    readonly Stack<GameObject> basePanelStack = new Stack<GameObject>();
    bool initialized;
    float staminaRedBlinkTimer;

    void Awake() { Instance = this; }
    void OnDestroy() { if(Instance == this) Instance = null; }

    void Start() { InitializeBeforePlayer(); Initialize(); }

    public void InitializeBeforePlayer() {
        if(!messagePanelView) messagePanelView = FindObjectOfType<MessagePanelView>();
        if(!missionPanelView) missionPanelView = FindObjectOfType<MissionPanelView>();
        if(!heartRatePanelView) heartRatePanelView = FindObjectOfType<HeartRatePanelView>();
        if(!interactPanelView) interactPanelView = FindObjectOfType<InteractPanelView>();
        if(!compassView) compassView = CompassView.Instance ? CompassView.Instance : FindObjectOfType<CompassView>();
        if(!lifePanelView) lifePanelView = FindObjectOfType<LifePanelView>();
        if(!currentRpPanelView) currentRpPanelView = FindObjectOfType<CurrentRpPanelView>();
        if(interactPanelView) interactPanelView.Hide();
    }

    public void Initialize() {
        if(initialized) return;
        initialized = true;
        if(!player) player = PlayerController.Instance ? PlayerController.Instance : FindObjectOfType<PlayerController>();
        if(!uiPlayerController) uiPlayerController = FindObjectOfType<UiPlayerController>();
        if(uiPlayerController) {
            uiPlayerController.Initialize();
            uiPlayerController.Hide();
        }
        faceCameraController = FindObjectOfType<FaceCameraController>();
        bodyCameraController = FindObjectOfType<BodyCameraController>();
        if(faceCameraController) {
            if(player) faceCameraController.Initialize(player.transform);
            if(faceCameraImage) faceCameraImage.texture = faceCameraController.Texture;
            faceCameraController.SetActive(true);
        }
        if(bodyCameraController) {
            if(bodyCameraImage) bodyCameraImage.texture = bodyCameraController.Texture;
            bodyCameraController.SetActiveCamera(false);
        }
        if(faceCameraObject) faceCameraObject.SetActive(faceCameraController != null);
        if(!gameOverController) gameOverController = FindObjectOfType<GameOverController>();
        if(!slowAssistManager) slowAssistManager = FindObjectOfType<SlowAssistManager>();
        if(missionPanelView) {
            missionPanelView.missionManager = MissionManager.Ensure();
            missionPanelView.Refresh();
        }
        if(npcDirectionPanelView == null) npcDirectionPanelView = FindObjectOfType<NpcDirectionPanelView>();
    }

    void LateUpdate() {
        if(!initialized) Initialize();
        if(!player) player = PlayerController.Instance;
        if(!player || !player.State || IsForceDeActive) return;
        var st = player.State;
        if(staminaGauge) staminaGauge.SetValue(st.MaxStamina > 0f ? st.Stamina / st.MaxStamina : 0f);
        if(mentalGauge) mentalGauge.SetValue(st.MaxMental > 0f ? st.Mental / st.MaxMental : 0f);
        if(moistureGauge) moistureGauge.SetValue(st.Moisture / 100f);
        if(ecstasyGauge) ecstasyGauge.SetValue(st.Ecstasy / 100f);
        if(moistureIcon) moistureIcon.enabled = st.Moisture > 1f;
        if(ecstasyHeartIcon) ecstasyHeartIcon.enabled = st.Ecstasy > 1f;
        if(rpBonusText) rpBonusText.text = Mathf.RoundToInt(st.RpBonus).ToString();
        if(bareyasusaText) bareyasusaText.text = Mathf.RoundToInt(st.Bareyasusa).ToString();
        if(currentRpPanelView) currentRpPanelView.SetRp(st.RpBonus);
        if(lifePanelView) lifePanelView.Refresh(st.Life, st.MaxLife);
        if(invisibleVignette) {
            float target = st.IsInvisible ? 0.35f : 0f;
            var c = invisibleVignette.color; c.a = Mathf.MoveTowards(c.a, target, Time.deltaTime * 2f); invisibleVignette.color = c;
        }
        if(BlindVignette) {
            float target = st.IsBlinded ? 0.8f : 0f;
            var c = BlindVignette.color; c.a = Mathf.MoveTowards(c.a, target, Time.deltaTime * 2f); BlindVignette.color = c;
        }
        if(staminaRedBlinkTimer > 0f) {
            staminaRedBlinkTimer -= Time.deltaTime;
            if(staminaRedBlinkTimer <= 0f) IsOpenSomeCancelInputUi = false;
        }
        UpdateInteract();
        if(slowAssistManager && slowAssistManager.IsActive) {
            if(staminaGauge) { }
        }
    }

    void UpdateInteract() {
        InteractAreaController best = null;
        float bestDist = float.MaxValue;
        if(player) {
            for(int i = InteractAreaController.ActiveAreas.Count - 1; i >= 0; i--) {
                var area = InteractAreaController.ActiveAreas[i];
                if(!area || !area.isActiveAndEnabled) continue;
                float d = Vector3.Distance(area.transform.position, player.transform.position);
                if(area.PlayerInRange && d < bestDist) { best = area; bestDist = d; }
            }
        }
        currentInteractArea = best;
        if(interactPanelView) {
            if(best && !IsOpenSomeCancelInputUi) interactPanelView.Show(best.PromptText);
            else interactPanelView.Hide();
        }
        if(best && !PlayerLocomotion.TestMode) {
            if(!IsOpenSomeCancelInputUi && Input.GetKeyDown(KeyCode.F)) best.Interact();
        }
    }

    public void OnInteract(InteractAreaController area) {
        if(!area) return;
        if(messagePanelView) messagePanelView.Show(area.PromptText);
        if(area.type == 14 || area.type == 19) {
            var mm = MissionManager.Instance;
            if(mm && mm.HasActiveMissions) {
                foreach(var m in mm.MissionList) if(!m.IsComplete) { mm.Advance(m.Name, 0.25f); break; }
            }
        }
    }

    public void OnMissionComplete(MissionState mission) {
        if(messagePanelView && mission != null) messagePanelView.AddMessage("任务完成: " + mission.Name, 4f);
    }

    public void OnGameOver() {
        IsForceDeActive = true;
        if(gameOverController) gameOverController.Begin();
    }

    public void SetSexModeUi(bool sexMode) {
        if(sexManualParent) sexManualParent.SetActive(sexMode);
        if(nomalManualParent) nomalManualParent.SetActive(!sexMode);
    }

    public void Open(GameObject panel) {
        if(!panel) return;
        panel.SetActive(true);
        basePanelStack.Push(panel);
        IsOpenSomeCancelInputUi = true;
    }

    public void PushBasePanel(GameObject panel) { Open(panel); }

    public void PopBasePanel() {
        if(basePanelStack.Count == 0) { IsOpenSomeCancelInputUi = false; return; }
        var top = basePanelStack.Pop();
        if(top) top.SetActive(false);
        IsOpenSomeCancelInputUi = basePanelStack.Count > 0;
    }

    public GameObject GetCurrentBasePanelView() { return basePanelStack.Count > 0 ? basePanelStack.Peek() : null; }

    public void SetVisibleRightDownInfo(bool visible) {
        if(statusInfoObject) statusInfoObject.SetActive(visible);
        if(shortcutSlotParent) shortcutSlotParent.SetActive(visible);
        if(shortcutSlotParent2) shortcutSlotParent2.SetActive(visible);
    }

    public void OnChangeStage() {
        if(player && player.State) {
            if(CurrentRpApart) CurrentRpApart.SetActive(true);
            if(CurrentRpOtherMap) CurrentRpOtherMap.SetActive(false);
        }
    }

    public void StaminaRedBlink() {
        staminaRedBlinkTimer = 0.6f;
        IsOpenSomeCancelInputUi = true;
        if(StaminaGaugeAnimator) StaminaGaugeAnimator.SetTrigger("Blink");
    }

    public void OpenFadeInTransStage() { IsOpenFade = true; }

    public void ResetForceDeActive() { IsForceDeActive = false; }

    public void SetFaceCameraVisible(bool visible) {
        if(faceCameraObject) faceCameraObject.SetActive(visible);
        if(faceCameraController) faceCameraController.SetActive(visible);
    }

    public void SetBodyCameraVisible(bool visible) {
        if(bodyCameraController) bodyCameraController.SetActiveCamera(visible);
    }
}
}

