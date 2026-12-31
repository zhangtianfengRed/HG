using UnityEditor;
using UnityEngine;
using UnityEngine.UI;
using System.Linq;
using System;
using System.Collections.Generic;
using ExposureUnnoticed2.Scripts.UI;
using ExposureUnnoticed2.ObjectUI.SelectDifficultyPanel;
using ExposureUnnoticed2.ObjectUI.ChooseDildoPanelView;
using ExposureUnnoticed2.ObjectUI.SaveDataSelectPanel;
using ExposureUnnoticed2.Object3D.Player.Scripts;
using ExposureUnnoticed2.Object3D.Camera;
using ExposureUnnoticed2.Scripts.InGame;
using ExposureUnnoticed2.Scripts.Mission;
using ExposureUnnoticed2.Scripts.Sound;
using ExposureUnnoticed2.Scripts.Save;
using ExposureUnnoticed2.Object3D.IngameManager;
using ExposureUnnoticed2.Object3D.UIPlayer;
using ExposureUnnoticed2.Object3D.InteractArea;
using ExposureUnnoticed2.Object3D.NPC.Script;
using ExposureUnnoticed2.Object3D.Player.Scripts.Clothes;
using UnityEngine.Rendering.PostProcessing;
using UnityEngine.Animations.Rigging;
using AkilliMum.Standard.Mirror;

// Batch-mode Play verification: title flow -> Apartment -> InGameManager spawns the recovered Player ->
// PlayerController/PlayerLocomotion/BaseCameraController respond to input (driven via PlayerLocomotion.Test* fields).
[InitializeOnLoad]
public static class InGameTrial {
    const string Key = "Recovered.InGameTrial";
    static int step, frame;
    static double started, next, phaseStart;
    static Vector3 markPos;
    static float markYaw, markEye, walkDist, runDist, jumpY;
    static int phase;
    static TitleTrialProxy proxy = new TitleTrialProxy();
    static InGameTrial() { if(SessionState.GetBool(Key, false)) EditorApplication.update += Tick; }
    public static void Run() {
        RecoveryCheck.OpenTitle();
        SessionState.SetBool(Key, true);
        EditorApplication.EnterPlaymode();
    }
    class TitleTrialProxy { }
    static void Click(Component root, string method, int id = 0) {
        var candidates = root.GetComponentsInChildren<Button>().Where(b => b.onClick.GetPersistentEventCount() > 0 && b.onClick.GetPersistentMethodName(0) == method).ToArray();
        var b = candidates[id];
        if(!b.IsInteractable()) throw new Exception("disabled " + method);
        var ev = UnityEngine.EventSystems.EventSystem.current;
        if(!ev) throw new Exception("No EventSystem");
        var rect = (RectTransform)b.transform;
        Canvas.ForceUpdateCanvases();
        var canvas = b.GetComponentInParent<Canvas>().rootCanvas;
        var camera = canvas.renderMode == RenderMode.ScreenSpaceOverlay ? null : canvas.worldCamera;
        var point = RectTransformUtility.WorldToScreenPoint(camera, rect.TransformPoint(rect.rect.center));
        var data = new UnityEngine.EventSystems.PointerEventData(ev) { position = point };
        var hits = new List<UnityEngine.EventSystems.RaycastResult>();
        ev.RaycastAll(data, hits);
        var first = hits.Count > 0 ? hits[0].gameObject : null;
        Debug.Log("InGameTrial pointer " + method + " hit=" + first + " target=" + b.name);
        if(!first || first.GetComponentInParent<Button>() != b) throw new Exception("Pointer blocked " + method);
        UnityEngine.EventSystems.ExecuteEvents.ExecuteHierarchy(first, data, UnityEngine.EventSystems.ExecuteEvents.pointerClickHandler);
    }
    static void End(int code) {
        SessionState.SetBool(Key, false);
        EditorApplication.update -= Tick;
        EditorApplication.Exit(code);
    }
    static void Next(double delay = 0.8) { next = EditorApplication.timeSinceStartup + delay; }
    static void Tick() {
        if(started == 0) started = EditorApplication.timeSinceStartup;
        try {
            if(EditorApplication.timeSinceStartup - started > 280) throw new Exception("InGameTrial timeout step=" + step + " phase=" + phase);
            if(EditorApplication.timeSinceStartup < next || !EditorApplication.isPlaying || Time.frameCount < frame + 10) return;
            frame = Time.frameCount;
            var sceneName = UnityEngine.SceneManagement.SceneManager.GetActiveScene().name;
            if(step < 8) {
                var title = TitleSceneView.Instance;
                if(!title) throw new Exception("no title");
                switch(step) {
                    case 0: if(!title.AtTitle) return; Click(title, "OnClickLanguage"); break;
                    case 1: Click(UnityEngine.Object.FindObjectOfType<ChooseLanguageView>(), "OnClickLanguage", 2); Click(UnityEngine.Object.FindObjectOfType<ChooseLanguageView>(), "OnClickOk"); break;
                    case 2: Click(title, "OnClickNewGame"); break;
                    case 3: var difficulty = UnityEngine.Object.FindObjectOfType<SelectDifficultyPanelView>(); Click(difficulty, "OnClickItem", 1); Click(difficulty, "OnClickDecide"); break;
                    case 4: UnityEngine.Object.FindObjectOfType<ManualSavePanelView>().OnClickClose(); break;
                    case 5: Click(title, "OnClickNewGame"); break;
                    case 6: Click(UnityEngine.Object.FindObjectOfType<SelectDifficultyPanelView>(), "OnClickDecide"); break;
                    case 7: Click(UnityEngine.Object.FindObjectOfType<ManualSavePanelView>().itemParent, "OnClick"); break;
                }
                step++; Next(); return;
            }
            if(sceneName != "Apartment") { Next(0.2); return; }
            if(phase == 0) {
                // wait for InGameManager.Start to spawn the player
                if(!InGameManager.Instance || !PlayerController.Instance || !PlayerController.Instance.IsInitialized) { Next(0.2); return; }
                var pc = PlayerController.Instance;
                var cc = pc.CharacterController;
                var cam = BaseCameraController.Instance;
                if(!cc || !pc.Locomotion) throw new Exception("player components missing cc=" + cc + " loco=" + pc.Locomotion);
                if(!cam) throw new Exception("no BaseCameraController");
                var allTs = UnityEngine.Object.FindObjectsOfType<Transform>(true);
                var missing = allTs.Sum(t => GameObjectUtility.GetMonoBehavioursWithMissingScriptCount(t.gameObject));
                var missingNames = string.Join(",", allTs.Where(t => GameObjectUtility.GetMonoBehavioursWithMissingScriptCount(t.gameObject) > 0).Select(t => t.name + "(" + GameObjectUtility.GetMonoBehavioursWithMissingScriptCount(t.gameObject) + ")").Take(12).ToArray());
                Debug.Log("InGameTrial spawned player pos=" + pc.transform.position + " rot=" + pc.transform.eulerAngles + " ccEnabled=" + cc.enabled + " grounded=" + cc.isGrounded + " avatar=" + (pc.Avatar ? pc.Avatar.name : "none") + " camera=" + cam.name + " missingScripts=" + missing + " on=" + missingNames);
                if(pc.Avatar == null) Debug.LogWarning("InGameTrial: avatar reference missing");
                markPos = pc.transform.position;
                phaseStart = EditorApplication.timeSinceStartup;
                phase = 1; Next(0.3); return;
            }
            if(phase == 1) {
                // settle: wait until grounded or 3s, then start movement checks
                var pc = PlayerController.Instance;
                var loco = pc.Locomotion;
                if(!pc.CharacterController.isGrounded && EditorApplication.timeSinceStartup - phaseStart < 3) { Next(0.2); return; }
                Debug.Log("InGameTrial settled pos=" + pc.transform.position + " grounded=" + pc.CharacterController.isGrounded + " yaw=" + loco.Yaw);
                loco.ControlEnabled = true;
                PlayerLocomotion.TestMode = true;
                PlayerLocomotion.TestMove = new Vector2(0, 1); PlayerLocomotion.TestLook = Vector2.zero;
                PlayerLocomotion.TestRun = false; PlayerLocomotion.TestCrouch = false; PlayerLocomotion.TestJump = false;
                markPos = pc.transform.position; markYaw = loco.Yaw;
                phaseStart = EditorApplication.timeSinceStartup;
                phase = 2; Next(0.1); return;
            }
            if(phase == 2) {
                if(EditorApplication.timeSinceStartup - phaseStart < 0.7) { Next(0.05); return; }
                var pc = PlayerController.Instance;
                walkDist = Vector3.Distance(new Vector3(markPos.x, 0, markPos.z), new Vector3(pc.transform.position.x, 0, pc.transform.position.z));
                Debug.Log("InGameTrial walk dist=" + walkDist + " speed=" + pc.Locomotion.CurrentMoveSpeed + " pos=" + pc.transform.position);
                if(walkDist < 0.3f) throw new Exception("walk failed dist=" + walkDist);
                PlayerLocomotion.TestRun = true;
                markPos = pc.transform.position;
                phaseStart = EditorApplication.timeSinceStartup;
                phase = 3; Next(0.05); return;
            }
            if(phase == 3) {
                if(EditorApplication.timeSinceStartup - phaseStart < 0.7) { Next(0.05); return; }
                var pc = PlayerController.Instance;
                runDist = Vector3.Distance(new Vector3(markPos.x, 0, markPos.z), new Vector3(pc.transform.position.x, 0, pc.transform.position.z));
                Debug.Log("InGameTrial run dist=" + runDist + " speed=" + pc.Locomotion.CurrentMoveSpeed + " running=" + pc.Locomotion.IsRunning);
                if(!pc.Locomotion.IsRunning || runDist <= walkDist) throw new Exception("run failed run=" + runDist + " walk=" + walkDist);
                PlayerLocomotion.TestRun = false;
                PlayerLocomotion.TestMove = Vector2.zero;
                PlayerLocomotion.TestLook = new Vector2(1, 0);
                markYaw = pc.Locomotion.Yaw;
                phaseStart = EditorApplication.timeSinceStartup;
                phase = 4; Next(0.05); return;
            }
            if(phase == 4) {
                if(EditorApplication.timeSinceStartup - phaseStart < 0.4) { Next(0.05); return; }
                var pc = PlayerController.Instance;
                var dYaw = Mathf.Abs(Mathf.DeltaAngle(markYaw, pc.Locomotion.Yaw));
                Debug.Log("InGameTrial look dYaw=" + dYaw + " yaw=" + pc.Locomotion.Yaw);
                if(dYaw < 5f) throw new Exception("look failed dYaw=" + dYaw);
                PlayerLocomotion.TestLook = Vector2.zero;
                PlayerLocomotion.TestCrouch = true;
                phaseStart = EditorApplication.timeSinceStartup;
                phase = 5; Next(0.2); return;
            }
            if(phase == 5) {
                var pc = PlayerController.Instance;
                markEye = pc.EyeHeight;
                Debug.Log("InGameTrial crouch=" + pc.Locomotion.IsCrouching + " height=" + pc.CharacterController.height + " eye=" + markEye);
                if(!pc.Locomotion.IsCrouching || pc.CharacterController.height > 1.2f) throw new Exception("crouch failed");
                PlayerLocomotion.TestCrouch = false;
                phaseStart = EditorApplication.timeSinceStartup;
                phase = 6; Next(0.3); return;
            }
            if(phase == 6) {
                var pc = PlayerController.Instance;
                Debug.Log("InGameTrial stand height=" + pc.CharacterController.height + " eye=" + pc.EyeHeight + " grounded=" + pc.CharacterController.isGrounded);
                if(pc.CharacterController.height < 1.5f) throw new Exception("stand failed");
                if(!pc.CharacterController.isGrounded) { Next(0.2); return; }
                jumpY = pc.transform.position.y;
                PlayerLocomotion.TestJump = true;
                phaseStart = EditorApplication.timeSinceStartup;
                phase = 7; Next(0.12); return;
            }
            if(phase == 7) {
                var pc = PlayerController.Instance;
                PlayerLocomotion.TestJump = false;
                Debug.Log("InGameTrial jump y=" + pc.transform.position.y + " from=" + jumpY + " grounded=" + pc.CharacterController.isGrounded);
                if(pc.transform.position.y <= jumpY + 0.05f) throw new Exception("jump failed y=" + pc.transform.position.y + " from=" + jumpY);
                phase = 8; Next(0.1); return;
            }
            if(phase == 8) {
                var pc = PlayerController.Instance;
                var cam = BaseCameraController.Instance;
                float expectedY = pc.transform.position.y + pc.EyeHeight;
                float dy = Mathf.Abs(cam.transform.position.y - expectedY);
                float dHoriz = Vector2.Distance(new Vector2(cam.transform.position.x, cam.transform.position.z), new Vector2(pc.transform.position.x, pc.transform.position.z));
                Debug.Log("InGameTrial camera pos=" + cam.transform.position + " player=" + pc.transform.position + " eye=" + pc.EyeHeight + " dy=" + dy + " dHoriz=" + dHoriz + " camRot=" + cam.transform.eulerAngles);
                if(dy > 0.3f || dHoriz > 0.3f) throw new Exception("camera not following player dy=" + dy + " dHoriz=" + dHoriz);
                cam.SetThirdPerson(true);
                phase = 9; Next(0.2); return;
            }
            if(phase == 9) {
                var cam = BaseCameraController.Instance;
                var pc = PlayerController.Instance;
                if(!cam.IsThirdPerson) throw new Exception("third person mode not applied");
                float dist = Vector3.Distance(cam.transform.position, pc.transform.position);
                Debug.Log("InGameTrial third-person cam pos=" + cam.transform.position + " dist=" + dist + " mode=" + cam.Mode);
                if(dist < 0.5f || dist > 3.0f) throw new Exception("third person camera distance " + dist);
                cam.SetInventoryCamera(true);
                phase = 10; Next(0.2); return;
            }
            if(phase == 10) {
                var cam = BaseCameraController.Instance;
                var pc = PlayerController.Instance;
                if(cam.Mode != BaseCameraController.ViewMode.Inventory) throw new Exception("inventory camera mode not applied: " + cam.Mode);
                Debug.Log("InGameTrial inventory camera pos=" + cam.transform.position + " mode=" + cam.Mode + " dist=" + Vector3.Distance(cam.transform.position, pc.transform.position));
                cam.SetInventoryCamera(false);
                if(cam.Mode == BaseCameraController.ViewMode.Inventory) throw new Exception("inventory camera did not exit");
                var uiPlayer = UnityEngine.Object.FindObjectOfType<UiPlayerController>();
                if(!uiPlayer) throw new Exception("no UiPlayerController");
                uiPlayer.Initialize();
                uiPlayer.ShowPose(2);
                Debug.Log("InGameTrial UiPlayer shown=" + uiPlayer.IsShown + " instance=" + (uiPlayer.InstanceObject ? uiPlayer.InstanceObject.name : "null") + " pose=" + uiPlayer.PoseId + " animator=" + (uiPlayer.UiPlayerAnimator ? uiPlayer.UiPlayerAnimator.name : "null"));
                if(!uiPlayer.IsShown || !uiPlayer.InstanceObject) throw new Exception("UiPlayer not instantiated");
                uiPlayer.Hide();
                if(uiPlayer.IsShown) throw new Exception("UiPlayer hide failed");
                var st = pc.State;
                st.Stamina = 50f; st.MaxStamina = 100f; st.Mental = 25f; st.MaxMental = 100f; st.Ecstasy = 60f; st.Moisture = 40f; st.RpBonus = 0f;
                pc.AddRp(123f);
                phase = 11; Next(0.25); return;
            }
            if(phase == 11) {
                var uiMgr = InGameUiManager.Instance;
                if(!uiMgr) throw new Exception("no InGameUiManager");
                var pc = PlayerController.Instance;
                Debug.Log("InGameTrial HUD stamina=" + uiMgr.staminaGauge.Value + " mental=" + uiMgr.mentalGauge.Value + " ecstasy=" + uiMgr.ecstasyGauge.Value + " moisture=" + uiMgr.moistureGauge.Value + " rpText=" + (uiMgr.rpBonusText ? uiMgr.rpBonusText.text : "null") + " heart=" + (uiMgr.heartRatePanelView ? uiMgr.heartRatePanelView.displayHeartRate : -1f) + " life=" + (uiMgr.lifePanelView ? uiMgr.lifePanelView.GetType().Name : "null") + " faceTex=" + (uiMgr.faceCameraImage ? (uiMgr.faceCameraImage.texture ? uiMgr.faceCameraImage.texture.name : "null") : "null"));
                if(uiMgr.staminaGauge.Value < 0.45f || uiMgr.staminaGauge.Value > 0.55f) throw new Exception("stamina gauge " + uiMgr.staminaGauge.Value);
                if(uiMgr.mentalGauge.Value < 0.2f || uiMgr.mentalGauge.Value > 0.3f) throw new Exception("mental gauge " + uiMgr.mentalGauge.Value);
                if(uiMgr.ecstasyGauge.Value < 0.55f || uiMgr.ecstasyGauge.Value > 0.65f) throw new Exception("ecstasy gauge " + uiMgr.ecstasyGauge.Value);
                if(uiMgr.moistureGauge.Value < 0.35f || uiMgr.moistureGauge.Value > 0.45f) throw new Exception("moisture gauge " + uiMgr.moistureGauge.Value);
                if(uiMgr.rpBonusText && uiMgr.rpBonusText.text != "123") throw new Exception("rp text " + uiMgr.rpBonusText.text);
                if(uiMgr.heartRatePanelView && uiMgr.heartRatePanelView.displayHeartRate <= 0f) throw new Exception("heart rate not updated");
                if(!uiMgr.faceCameraImage || !uiMgr.faceCameraImage.texture) throw new Exception("face camera texture missing");
                var area = UnityEngine.Object.FindObjectOfType<InteractAreaController>();
                if(!area) throw new Exception("no InteractAreaController");
                markPos = area.transform.position;
                area.OnTriggerEnter(pc.CharacterController);
                phase = 12; Next(0.2); return;
            }
            if(phase == 12) {
                var uiMgr = InGameUiManager.Instance;
                var area = UnityEngine.Object.FindObjectOfType<InteractAreaController>();
                Debug.Log("InGameTrial interact area=" + (uiMgr.currentInteractArea ? uiMgr.currentInteractArea.name : "null") + " panel=" + (uiMgr.interactPanelView && uiMgr.interactPanelView.contents ? uiMgr.interactPanelView.contents.activeSelf : false) + " text=" + (uiMgr.interactPanelView ? uiMgr.interactPanelView.CurrentText : "null") + " msgCount=" + (uiMgr.messagePanelView ? uiMgr.messagePanelView.ItemCount : -1));
                if(uiMgr.currentInteractArea != area) throw new Exception("interact area not tracked");
                if(!uiMgr.interactPanelView || !uiMgr.interactPanelView.contents.activeSelf) throw new Exception("interact panel hidden");
                uiMgr.OnInteract(area);
                area.OnTriggerExit(PlayerController.Instance.CharacterController);
                phase = 13; Next(0.2); return;
            }
            if(phase == 13) {
                var uiMgr = InGameUiManager.Instance;
                if(uiMgr.interactPanelView.contents.activeSelf) throw new Exception("interact panel still visible after exit");
                if(!uiMgr.messagePanelView || uiMgr.messagePanelView.ItemCount < 1) throw new Exception("message panel did not receive interaction message");
                var sm = InGameSoundManager.Instance;
                var bgm = BgmController.Instance;
                var uiSound = UiSoundPlayer.Instance;
                if(!sm) throw new Exception("no InGameSoundManager");
                if(sm.footStepHeel == null || sm.footStepHeel.Length == 0) throw new Exception("no footstep clips bound");
                if(!bgm) throw new Exception("no BgmController");
                if(!bgm.isPlay) throw new Exception("bgm not playing seType=" + bgm.currentSeType);
                var clip = sm.GetClip(13);
                if(!clip) throw new Exception("no buyMachine clip");
                if(!uiSound) throw new Exception("no UiSoundPlayer");
                uiSound.PlayOneShot(clip);
                var npcMgr = NpcManager.Instance;
                Debug.Log("InGameTrial sound footSteps=" + sm.footStepHeel.Length + " bgmType=" + bgm.currentSeType + " bgmPlay=" + bgm.isPlay + " clip=" + clip.name + " npcCount=" + (npcMgr ? npcMgr.NpcCount : -1));
                if(!npcMgr || npcMgr.NpcCount < 1) throw new Exception("npc not spawned");
                var mm = MissionManager.Ensure();
                mm.Clear();
                mm.StartMission("测试任务", 100f, 1f);
                phase = 14; Next(0.2); return;
            }
            if(phase == 14) {
                var mm = MissionManager.Instance;
                var pc = PlayerController.Instance;
                var uiMgr = InGameUiManager.Instance;
                if(uiMgr.missionPanelView) uiMgr.missionPanelView.Refresh();
                int before = uiMgr.messagePanelView ? uiMgr.messagePanelView.ItemCount : 0;
                Debug.Log("InGameTrial mission panelItems=" + (uiMgr.missionPanelView ? uiMgr.missionPanelView.ActiveItemCount : -1) + " rp=" + pc.Rp + " msgBefore=" + before);
                if(!uiMgr.missionPanelView || uiMgr.missionPanelView.ActiveItemCount < 1) throw new Exception("mission panel item not created");
                float rp0 = pc.Rp;
                mm.Advance("测试任务", 1f);
                if(!mm.MissionList[0].IsComplete) throw new Exception("mission not completed");
                if(pc.Rp < rp0 + 99f) throw new Exception("mission reward not granted rp=" + pc.Rp + " before=" + rp0);
                phase = 15; Next(0.2); return;
            }
            if(phase == 15) {
                var uiMgr = InGameUiManager.Instance;
                if(!uiMgr.messagePanelView || uiMgr.messagePanelView.ItemCount < 1) throw new Exception("mission complete message missing");
                var stage = StageController.Instance;
                if(!stage) throw new Exception("no StageController");
                if(stage.StageType != 0 && stage.StageType != 10) throw new Exception("stage type " + stage.StageType);
                if(!stage.CurrentStageRecord) throw new Exception("stage record missing for " + stage.StageType);
                stage.SetNight(true);
                Debug.Log("InGameTrial stage type=" + stage.StageType + " record=" + (stage.CurrentStageRecord ? stage.CurrentStageRecord.SceneName : "null") + " night=" + stage.IsNight + " bgmNight=" + (BgmController.Instance ? BgmController.Instance.IsNight : false) + " bgmType=" + (BgmController.Instance ? BgmController.Instance.currentSeType : -1));
                if(!stage.IsNight) throw new Exception("stage night not applied");
                if(BgmController.Instance && !BgmController.Instance.IsNight) throw new Exception("bgm night flag not applied");
                stage.SetNight(false);
                GearChecks.Run(PlayerController.Instance);
                var slow = SlowAssistManager.Instance;
                if(!slow) throw new Exception("no SlowAssistManager");
                slow.StartSlow(1.0f);
                phase = 16; Next(0.35); return;
            }
            if(phase == 16) {
                var slow = SlowAssistManager.Instance;
                Debug.Log("InGameTrial slow active=" + slow.IsActive + " timeScale=" + Time.timeScale + " remain=" + slow.remainTime);
                if(!slow.IsActive) throw new Exception("slow assist not active");
                if(Time.timeScale > 0.95f) throw new Exception("time scale not slowed " + Time.timeScale);
                slow.EndSlow();
                Time.timeScale = 1f;
                phase = 17; Next(0.15); return;
            }
            if(phase == 17) {
                var uiMgr = InGameUiManager.Instance;
                if(Time.timeScale < 0.99f) throw new Exception("time scale not restored " + Time.timeScale);
                // Save roundtrip: write slot 0, reload from disk, verify fields, then remove the test save.
                SaveSystem.CurrentSlot = 0;
                SaveSystem.Current = new SaveData {slot = 0, difficulty = 1, stageType = 0};
                var pstate = PlayerController.Instance.State;
                pstate.PlayTime = 321f; pstate.RpBonus = 0f;
                PlayerController.Instance.AddRp(654f);
                bool saved = SaveSystem.SaveCurrent();
                var loaded = SaveSystem.Load(0);
                Debug.Log("InGameTrial save saved=" + saved + " loaded=" + (loaded != null) + " playTime=" + (loaded != null ? loaded.playTime : -1f) + " rp=" + (loaded != null ? loaded.rp : -1f) + " difficulty=" + (loaded != null ? loaded.difficulty : -1) + " stage=" + (loaded != null ? loaded.stageType : -1) + " path=" + SaveSystem.PathFor(0));
                if(!saved || loaded == null) throw new Exception("save roundtrip failed");
                if(Mathf.Abs(loaded.playTime - 321f) > 0.01f || loaded.rp < 654f || loaded.difficulty != 1 || loaded.stageType != 0) throw new Exception("save data mismatch");
                SaveSystem.Delete(0);
                SaveSystem.CurrentSlot = -1;
                SaveSystem.Current = null;
                SetupFourSystemsRigs();
                phase = 18; Next(1.4); return;
            }
            if(phase == 18) {
                RunPhase18PhysicsAndRigChecks();
                phase = 19; Next(0.5); return;
            }
            if(phase == 19) {
                RunPhase19PostAndMirrorChecks();
                var uiMgr2 = InGameUiManager.Instance;
                uiMgr2.OnGameOver();
                var go = uiMgr2.gameOverController;
                Debug.Log("InGameTrial gameover controller=" + (go ? go.currentState.ToString() : "null") + " forceDeActive=" + uiMgr2.IsForceDeActive);
                if(!go || go.currentState == 0) throw new Exception("game over not triggered");
                go.End();
                uiMgr2.ResetForceDeActive();
                PlayerLocomotion.TestMode = false;
                Debug.Log("InGameTrial EXTENDED PASSED walk=" + walkDist + " run=" + runDist);
                End(0); return;
            }
        } catch(Exception e) { Debug.LogException(e); End(2); }
    }

    // --- Four systems verification: DynamicBone/Collider, Rigging ChainIK, PostProcessing, Planar Mirror ---
    static GameObject dbChainGoB, dbColGo, ppTestCamGo, ppTestVolGo;
    static DynamicBone dbTestA, dbTestB;
    static Transform seg1A, seg1B, tipA, tipB;
    static Vector3 seg1InitA, sphereCenterB, pivotA, pivotB;
    static DynamicBoneCollider sphereColB;
    static PostProcessLayer ppTestLayer;
    static PostProcessVolume ppTestVolume;
    static PostProcessProfile ppTestProfile;
    static ColorGrading ppCg;
    static RenderTexture ppTestRt;

    static DynamicBone BuildTestChain(string name, Vector3 pos, out Transform seg1, out Transform tip) {
        var rootGo = new GameObject(name);
        rootGo.transform.position = pos;
        rootGo.transform.rotation = Quaternion.identity;
        GameObject s0 = new GameObject("seg0"); s0.transform.SetParent(rootGo.transform, false); s0.transform.localPosition = Vector3.zero;
        GameObject s1 = new GameObject("seg1"); s1.transform.SetParent(s0.transform, false); s1.transform.localPosition = new Vector3(0.4f, 0f, 0f);
        GameObject s2 = new GameObject("seg2"); s2.transform.SetParent(s1.transform, false); s2.transform.localPosition = new Vector3(0.4f, 0f, 0f);
        GameObject s3 = new GameObject("tip"); s3.transform.SetParent(s2.transform, false); s3.transform.localPosition = new Vector3(0.4f, 0f, 0f);
        var db = rootGo.AddComponent<DynamicBone>();
        db.enabled = false;
        db.m_Root = s0.transform;
        db.m_Damping = 0.2f; db.m_Elasticity = 0f; db.m_Stiffness = 0f; db.m_Inert = 0f;
        db.m_Radius = 0.01f; db.m_Gravity = Vector3.zero; db.m_Force = new Vector3(0.15f, 0f, 0f);
        db.m_EndLength = 0f; db.m_EndOffset = Vector3.zero;
        db.m_UpdateRate = 60f; db.m_UpdateMode = DynamicBone.UpdateMode.Default; db.m_BlendWeight = 1f; db.m_Multithread = true;
        seg1 = s1.transform; tip = s3.transform;
        return db;
    }

    static void SetupFourSystemsRigs() {
        Transform tmpTip1, tmpTip2;
        dbTestA = BuildTestChain("DBTestChainA", new Vector3(1000f, 80f, 1000f), out seg1A, out tipA);
        seg1InitA = seg1A.position;
        dbTestB = BuildTestChain("DBTestChainB", new Vector3(1010f, 80f, 1000f), out seg1B, out tipB);
        pivotA = dbTestA.transform.position;
        pivotB = dbTestB.transform.position;
        dbTestA.enabled = true;
        dbTestB.enabled = true;
        dbColGo = new GameObject("DBTestSphereCollider");
        // Offset sphere horizontally (+0.08m) so a hanging chain drapes over its left (-X) side instead of aligning collinearly with the sphere center.
        // Sphere overlaps the chain's rest/extension line, offset slightly above (+Y) it so contact pushes the chain deterministically toward -Y.
        sphereCenterB = dbTestB.transform.position + new Vector3(0.50f, 0.04f, 0f);
        dbColGo.transform.position = sphereCenterB;
        sphereColB = dbColGo.AddComponent<DynamicBoneCollider>();
        sphereColB.m_Radius = 0.14f; sphereColB.m_Height = 0f; sphereColB.m_Radius2 = 0f;
        sphereColB.m_Center = Vector3.zero;
        sphereColB.m_Direction = DynamicBoneColliderBase.Direction.Y;
        sphereColB.m_Bound = DynamicBoneColliderBase.Bound.Outside;
        dbTestB.m_Colliders = new List<DynamicBoneColliderBase> { sphereColB };

        // PostProcessing test camera + global volume profile on dedicated layer 28.
        var sceneLayers = UnityEngine.Object.FindObjectsOfType<PostProcessLayer>();
        UnityEngine.Object resObj = null;
        foreach(var sl in sceneLayers) {
            var so = new UnityEditor.SerializedObject(sl);
            var prop = so.FindProperty("m_Resources");
            if(prop != null && prop.objectReferenceValue != null) { resObj = prop.objectReferenceValue; break; }
        }
        if(resObj == null) throw new Exception("scene PostProcessLayer m_Resources not resolved");
        var ppRes = (PostProcessResources)resObj;
        Debug.Log("InGameTrial PP sceneLayers=" + sceneLayers.Length + " res=" + ppRes.name + " bloomShader=" + (ppRes.shaders.bloom ? ppRes.shaders.bloom.name : "null") + " bloomSupported=" + (ppRes.shaders.bloom && ppRes.shaders.bloom.isSupported));
        if(!ppRes.shaders.bloom || !ppRes.shaders.bloom.isSupported) throw new Exception("official bloom shader missing or unsupported");

        ppTestCamGo = new GameObject("PPTestCamera");
        ppTestCamGo.transform.position = new Vector3(1500f, 300f, 1500f);
        ppTestCamGo.layer = 28;
        var cam = ppTestCamGo.AddComponent<Camera>();
        cam.enabled = false;
        cam.clearFlags = CameraClearFlags.SolidColor;
        cam.backgroundColor = new Color(0.8f, 0.8f, 0.8f, 1f);
        cam.cullingMask = 0;
        cam.allowHDR = true;
        cam.nearClipPlane = 0.1f; cam.farClipPlane = 100f;
        ppTestRt = new RenderTexture(64, 64, 24, RenderTextureFormat.ARGB32);
        ppTestRt.Create();
        cam.targetTexture = ppTestRt;
        ppTestLayer = ppTestCamGo.AddComponent<PostProcessLayer>();
        var lso = new UnityEditor.SerializedObject(ppTestLayer);
        lso.FindProperty("m_Resources").objectReferenceValue = resObj;
        lso.ApplyModifiedPropertiesWithoutUndo();
        ppTestLayer.volumeTrigger = ppTestCamGo.transform;
        ppTestLayer.volumeLayer = 1 << 28;
        ppTestLayer.antialiasingMode = PostProcessLayer.Antialiasing.None;

        ppTestVolGo = new GameObject("PPTestGlobalVolume");
        ppTestVolGo.layer = 28;
        ppTestVolGo.transform.position = new Vector3(1500f, 300f, 1500f);
        ppTestVolume = ppTestVolGo.AddComponent<PostProcessVolume>();
        ppTestVolume.isGlobal = true;
        ppTestVolume.weight = 1f;
        ppTestVolume.priority = 1000f;
        ppTestProfile = ScriptableObject.CreateInstance<PostProcessProfile>();
        ppCg = ppTestProfile.AddSettings<ColorGrading>();
        ppCg.active = true;
        ppCg.enabled.Override(true);
        ppCg.tonemapper.Override(Tonemapper.None);
        ppCg.colorFilter.Override(new Color(1f, 0.15f, 0.15f));
        ppTestVolume.sharedProfile = ppTestProfile;
        Debug.Log("InGameTrial PP test rig ready volumes=" + UnityEngine.Object.FindObjectsOfType<PostProcessVolume>().Length + " profileSettings=" + ppTestProfile.settings.Count);
    }

    static Color AverageRtColor(RenderTexture rt, out int redDominantPixels) {
        var prev = RenderTexture.active;
        RenderTexture.active = rt;
        var tex = new Texture2D(rt.width, rt.height, TextureFormat.RGB24, false);
        tex.ReadPixels(new Rect(0, 0, rt.width, rt.height), 0, 0);
        tex.Apply();
        RenderTexture.active = prev;
        var px = tex.GetPixels();
        float r = 0f, g = 0f, b = 0f;
        int redDom = 0;
        foreach(var c in px) {
            r += c.r; g += c.g; b += c.b;
            if(c.r > c.g + 0.25f && c.r > c.b + 0.25f) redDom++;
        }
        UnityEngine.Object.Destroy(tex);
        float inv = 1f / Mathf.Max(1, px.Length);
        redDominantPixels = redDom;
        return new Color(r * inv, g * inv, b * inv, 1f);
    }

    static void RunPhase18PhysicsAndRigChecks() {
        // 1. DynamicBone free swing vs collider-deflected chain.
        Vector3 offA = seg1A.position - pivotA;
        Vector3 offB = seg1B.position - pivotB;

        // Direct collider math unit check (OutsideSphere -> distance = radius + particleRadius).
        var uGo = new GameObject("UnitColTest");
        uGo.transform.position = new Vector3(500f, 0f, 500f);
        var uCol = uGo.AddComponent<DynamicBoneCollider>();
        uCol.m_Radius = 0.2f; uCol.m_Height = 0f; uCol.m_Radius2 = 0f; uCol.m_Center = Vector3.zero;
        uCol.m_Bound = DynamicBoneColliderBase.Bound.Outside;
        uCol.Prepare();
        Vector3 pt = uGo.transform.position + new Vector3(0.05f, 0f, 0f);
        bool hit = uCol.Collide(ref pt, 0.02f);
        float dCenter = Vector3.Distance(pt, uGo.transform.position);
        UnityEngine.Object.Destroy(uGo);
        Debug.Log("InGameTrial DynamicBoneCollider unit hit=" + hit + " pushedDist=" + dCenter);
        if(!hit || Mathf.Abs(dCenter - 0.22f) > 0.002f) throw new Exception("DynamicBoneCollider.Collide sphere math wrong: " + dCenter);

        Vector3 sphereOffLocal = sphereCenterB - pivotB;
        float distA = Vector3.Distance(offA, sphereOffLocal);
        float distB = Vector3.Distance(offB, sphereOffLocal);
        float diffAB = Vector3.Distance(offA, offB);
        float tipDiffAB = Vector3.Distance(tipA.position - pivotA, tipB.position - pivotB);
        Debug.Log($"InGameTrial DynamicBone sphereTest offA={offA} offB={offB} distToSphereCenterA={distA} distToSphereCenterB={distB} diffAB={diffAB} tipDiffAB={tipDiffAB}");
        if(offA.x < 0.35f || Mathf.Abs(offA.y) > 0.02f) throw new Exception("DynamicBone control chain did not stay near rest line: offA=" + offA);
        if(diffAB < 0.03f || offB.y > -0.02f || distB < distA + 0.03f) throw new Exception("DynamicBoneCollider did not deflect chain away from sphere: offA=" + offA + " offB=" + offB + " distA=" + distA + " distB=" + distB + " diffAB=" + diffAB);

        var playerDbs = PlayerController.Instance.GetComponentsInChildren<DynamicBone>(true);
        int enabledDb = 0;
        foreach(var d in playerDbs) if(d.enabled && d.m_Root) enabledDb++;
        Debug.Log("InGameTrial player DynamicBone components=" + playerDbs.Length + " enabledWithRoot=" + enabledDb);
        if(playerDbs.Length == 0) throw new Exception("player prefab has no DynamicBone components");

        // 2. Animation Rigging: official RigBuilder graph + ChainIKConstraint convergence.
        // Handcuffs (1) (parent of HandcuffsChain) is inactive by default; temporarily activate for the IK check and restore afterwards.
        var rbs = UnityEngine.Object.FindObjectsOfType<RigBuilder>(true);
        Debug.Log("InGameTrial RigBuilder candidates (incl. inactive)=" + rbs.Length);
        foreach(var r in rbs) Debug.Log("  RB on " + r.gameObject.name + " activeInHier=" + r.gameObject.activeInHierarchy + " enabled=" + r.enabled + " scriptType=" + (r.GetType().Assembly.GetName().Name));
        RigBuilder rb = null;
        if(PlayerController.Instance) {
            foreach(var r in PlayerController.Instance.GetComponentsInChildren<RigBuilder>(true)) { if(r.gameObject.name == "HandcuffsChain") rb = r; }
        }
        if(!rb) foreach(var r in rbs) { if(r.gameObject.name == "HandcuffsChain") rb = r; }
        if(!rb && rbs.Length > 0) rb = rbs[0];
        if(!rb) throw new Exception("no RigBuilder in scene (including inactive)");
        ChainIKConstraint chainIK = rb.GetComponentInChildren<ChainIKConstraint>(true);
        if(!chainIK) chainIK = UnityEngine.Object.FindObjectOfType<ChainIKConstraint>(true);
        if(!chainIK) throw new Exception("ChainIKConstraint missing");
        ChainIKConstraintData cd0 = chainIK.data;
        Transform target0 = cd0.target;

        // Activate the inactive handcuff ancestor(s) temporarily so RigBuilder/ChainIK run in hierarchy.
        var toggledGos = new System.Collections.Generic.List<GameObject>();
        Transform pIt = rb.transform;
        while(pIt && pIt != (PlayerController.Instance ? PlayerController.Instance.transform : null)) {
            if(!pIt.gameObject.activeSelf) { pIt.gameObject.SetActive(true); toggledGos.Add(pIt.gameObject); }
            pIt = pIt.parent;
        }
        bool prevTargetActive = target0 && target0.gameObject.activeSelf;
        if(target0 && !target0.gameObject.activeSelf) { target0.gameObject.SetActive(true); toggledGos.Add(target0.gameObject); }
        bool prevChainIKEnabled = chainIK.enabled, prevRbEnabled = rb.enabled;
        chainIK.enabled = true; rb.enabled = true;

        bool builtOk = rb.Build();
        if(!rb.graph.IsValid()) throw new Exception("RigBuilder graph invalid after Build()=" + builtOk);
        Debug.Log("InGameTrial RigBuilder on " + rb.gameObject.name + " active=" + rb.gameObject.activeInHierarchy + " layers=" + rb.layers.Count + " graphValid=" + rb.graph.IsValid() + " outputs=" + rb.graph.GetOutputCount());

        ChainIKConstraintData cd = chainIK.data;
        Transform rootT = cd.root, tipT = cd.tip, targetT = cd.target;
        if(!rootT || !tipT || !targetT) throw new Exception("ChainIK root/tip/target missing");
        Vector3 origTarget = targetT.position;
        // Measure chain reach length from root to tip through its ancestors.
        float chainLen = 0f;
        for(Transform cur = tipT; cur && cur != rootT; cur = cur.parent) chainLen += Vector3.Distance(cur.position, cur.parent.position);
        Vector3 rootToTip = tipT.position - rootT.position;
        if(rootToTip.sqrMagnitude < 1e-6f) rootToTip = Vector3.right;
        Vector3 perp = Vector3.Cross(rootToTip.normalized, Vector3.right);
        if(perp.sqrMagnitude < 0.01f) perp = Vector3.Cross(rootToTip.normalized, Vector3.up);
        perp.Normalize();
        // A reachable goal at 55% of chain length in a direction away from the rest tip position.
        Vector3 shifted = rootT.position + perp * (Mathf.Max(chainLen, 0.05f) * 0.55f);
        Vector3 tipBefore = tipT.position;
        float initialDist = Vector3.Distance(tipBefore, shifted);
        rb.graph.Play();
        for(int i = 0; i < 15; i++) {
            targetT.position = shifted;
            rb.Evaluate(0.016f);
        }
        Vector3 tipAfter = tipT.position;
        float finalDist = Vector3.Distance(tipAfter, shifted);
        targetT.position = origTarget;
        rb.Evaluate(0.016f);
        Debug.Log("InGameTrial ChainIK weight=" + chainIK.weight + " chainLen=" + chainLen + " root=" + rootT.name + " tip=" + tipT.name + " target=" + targetT.name + " tipBeforeToGoal=" + initialDist + " tipAfterToGoal=" + finalDist + " tipMoved=" + Vector3.Distance(tipAfter, tipBefore));

        // Restore handcuff inactive state and target position.
        foreach(var go in toggledGos) if(go) go.SetActive(false);
        if(target0 && prevTargetActive && !toggledGos.Contains(target0.gameObject)) target0.gameObject.SetActive(true);
        chainIK.enabled = prevChainIKEnabled;
        if(!prevRbEnabled) rb.enabled = false;

        if(!(finalDist < initialDist * 0.4f && Vector3.Distance(tipAfter, tipBefore) > 0.002f)) throw new Exception("ChainIK did not converge toward target: before=" + initialDist + " after=" + finalDist);
    }

    static void RunPhase19PostAndMirrorChecks() {
        // 3. PostProcessing pixel-level effect check on test camera render target.
        var testCam = ppTestCamGo.GetComponent<Camera>();
        ppTestLayer.enabled = false;
        testCam.Render();
        int redOff;
        Color avgOff = AverageRtColor(ppTestRt, out redOff);
        ppTestLayer.enabled = true;
        testCam.Render();
        int redOn;
        Color avgOn = AverageRtColor(ppTestRt, out redOn);
        Debug.Log("InGameTrial PostProcessing render avgOff=" + avgOff + " avgOn=" + avgOn + " expectedRedFilter=(1,0.15,0.15)");
        if(avgOff.g < 0.6f) throw new Exception("PostProcessing baseline render unexpected color " + avgOff);
        if(!(avgOn.g < avgOff.g * 0.5f && avgOn.b < avgOff.b * 0.5f && avgOn.r > avgOff.r * 0.7f)) throw new Exception("PostProcessing ColorGrading effect did not alter render output");
        var sceneVols = UnityEngine.Object.FindObjectsOfType<PostProcessVolume>();
        int validProfiles = 0;
        foreach(var v in sceneVols) if(v.sharedProfile && v.sharedProfile.settings != null && v.sharedProfile.settings.Count > 0) validProfiles++;
        Debug.Log("InGameTrial scene PostProcessVolumes=" + sceneVols.Length + " withNonEmptyProfiles=" + validProfiles);

        UnityEngine.Object.Destroy(ppTestCamGo);
        UnityEngine.Object.Destroy(ppTestVolGo);
        UnityEngine.Object.Destroy(ppTestProfile);
        UnityEngine.Object.Destroy(ppCg);
        ppTestRt.Release();
        UnityEngine.Object.Destroy(ppTestRt);

        // 4. Planar mirror real-time reflection check on Apartment Plane Mirror.
        Renderer pmRenderer = null;
        foreach(var r in UnityEngine.Object.FindObjectsOfType<MeshRenderer>(true)) if(r.name == "Plane Mirror") pmRenderer = r;
        if(!pmRenderer) throw new Exception("Plane Mirror renderer not found in scene");
        if(!pmRenderer.gameObject.activeSelf) pmRenderer.gameObject.SetActive(true);
        var mms = UnityEngine.Object.FindObjectsOfType<AkilliMum.Standard.Mirror.MirrorManager>(true);
        MirrorManager mm = null;
        foreach(var m in mms) if(m.gameObject.name == "MainCamera") mm = m;
        if(!mm && mms.Length > 0) mm = mms[0];
        if(!mm) throw new Exception("no MirrorManager in scene");
        if(!mm.gameObject.activeInHierarchy) mm.gameObject.SetActive(true);
        mm.enabled = true;
        mm.IsEnabled = true;

        Transform tr = pmRenderer.transform;
        Vector3 upAxis = tr.up.normalized;
        var backT = tr.Find("MirrorBack");
        if(backT && Vector3.Dot(backT.position - tr.position, upAxis) > 0f) upAxis = -upAxis;
        Vector3 planePos = tr.position;

        var srcGo = new GameObject("MirrorSrcCamTest");
        srcGo.transform.position = planePos + upAxis * 2.2f;
        srcGo.transform.rotation = Quaternion.LookRotation(-upAxis, Vector3.up);
        var srcCam = srcGo.AddComponent<Camera>();
        srcCam.enabled = false;
        srcCam.fieldOfView = 60f; srcCam.nearClipPlane = 0.1f; srcCam.farClipPlane = 100f;
        srcCam.clearFlags = CameraClearFlags.SolidColor;
        srcCam.backgroundColor = new Color(0.3f, 0.35f, 0.4f, 1f);

        Camera prevAttached = mm._cameraAttached;
        mm._cameraAttached = srcCam;
        mm.ReflectLayers = ~0;
        mm.EnsureInitialized();
        if(mm.MirrorCount < 1) throw new Exception("MirrorManager found 0 mirror surfaces");
        RenderTexture mirrorRt = pmRenderer.sharedMaterial.GetTexture("_ReflectionTex") as RenderTexture;
        if(!mirrorRt || !mirrorRt.IsCreated()) throw new Exception("Plane Mirror material _ReflectionTex is not a live RenderTexture");
        if(!pmRenderer.sharedMaterial.shader.isSupported) throw new Exception("mirror shader not supported/compiled");

        mm.RenderReflectionNow(true);
        int redBefore;
        Color cBefore = AverageRtColor(mirrorRt, out redBefore);
        Debug.Log("InGameTrial Mirror initialized mirrors=" + mm.MirrorCount + " texSize=" + mirrorRt.width + "x" + mirrorRt.height + " baseAvgColor=" + cBefore + " shaderSupported=" + pmRenderer.sharedMaterial.shader.isSupported);

        // Projection alignment on mirror plane points between source camera and oblique reflection camera.
        Vector3 testPt = planePos + tr.right * 0.15f;
        Vector4 c1 = srcCam.projectionMatrix * srcCam.worldToCameraMatrix * new Vector4(testPt.x, testPt.y, testPt.z, 1f);
        Vector4 c2 = mm.ReflectionCamera.projectionMatrix * mm.ReflectionCamera.worldToCameraMatrix * new Vector4(testPt.x, testPt.y, testPt.z, 1f);
        Vector2 uv1 = new Vector2(c1.x / c1.w, c1.y / c1.w);
        Vector2 uv2 = new Vector2(c2.x / c2.w, c2.y / c2.w);
        float uvDiff = Vector2.Distance(uv1, uv2);
        Debug.Log("InGameTrial Mirror plane-point UV alignment diff=" + uvDiff);

        // Live scene-change test: put bright red cube in front of mirror, render reflection, then move away.
        GameObject cube = GameObject.CreatePrimitive(PrimitiveType.Cube);
        cube.name = "MirrorRedCubeTest";
        UnityEngine.Object.Destroy(cube.GetComponent<Collider>());
        cube.layer = 0;
        cube.transform.position = planePos + upAxis * 1.0f + Vector3.up * 0.2f;
        cube.transform.localScale = new Vector3(0.7f, 0.7f, 0.7f);
        var uShader = Shader.Find("Unlit/Color");
        Material cmat = uShader ? new Material(uShader) : new Material(Shader.Find("Universal Render Pipeline/Lit"));
        cmat.color = Color.red;
        cube.GetComponent<Renderer>().sharedMaterial = cmat;

        mm.RenderReflectionNow(true);
        int redDuring;
        Color cDuring = AverageRtColor(mirrorRt, out redDuring);
        cube.transform.position += Vector3.up * 200f;
        mm.RenderReflectionNow(true);
        int redAfterMove;
        Color cAfterMove = AverageRtColor(mirrorRt, out redAfterMove);
        UnityEngine.Object.Destroy(cube);
        UnityEngine.Object.Destroy(cmat);

        Debug.Log("InGameTrial Mirror live update cubePresent avg=" + cDuring + " redDomPixels=" + redDuring + " cubeRemoved avg=" + cAfterMove + " redDomPixels=" + redAfterMove + " renderedFrames=" + mm.RenderedFrames);
        if(uvDiff > 0.01f) throw new Exception("mirror reflection projection not aligned on mirror plane: " + uvDiff);
        if(!(cDuring.r - cAfterMove.r > 0.03f || redDuring - redAfterMove > 30)) throw new Exception("mirror RenderTexture did not reflect live red cube change");
        mm.RenderedFrames.ToString();
        mm._cameraAttached = prevAttached;
        UnityEngine.Object.Destroy(srcGo);

        if(dbTestA) UnityEngine.Object.Destroy(dbTestA.gameObject);
        if(dbTestB) UnityEngine.Object.Destroy(dbTestB.gameObject);
        if(dbColGo) UnityEngine.Object.Destroy(dbColGo);
    }
}
