using UnityEngine;
using ExposureUnnoticed2.Object3D.Camera;
using UnityEngine.Serialization;

namespace ExposureUnnoticed2.Object3D.Player.Scripts {
// Recovered from Player.prefab (guid b12b0f64d5845f0150fcf957eb5e2141) and native PlayerController (0x180665ec0..).
// The prefab only serializes BodyCameraObject and PlayerAvatarObjectReferencer; runtime systems are created in Initialize.
public class PlayerController : MonoBehaviour {
    public static PlayerController Instance {get; private set;}
    public GameObject BodyCameraObject {get; set;}
    public PlayerAvatarObjectReferencer PlayerAvatarObjectReferencer;

    public CharacterController CharacterController {get; private set;}
    public PlayerLocomotion Locomotion {get; private set;}
    public FPCameraController FirstPersonCamera {get; private set;}
    public Transform Avatar {get; private set;}
    public PlayerStateModel State {get; private set;}
    public PlayerClassAccessor Pca {get; private set;}
    public bool IsInitialized {get; private set;}
    public int PlayerState {get; private set;} // 0 = normal
    public float EyeHeight => Locomotion ? Locomotion.EyeHeight : 1.45f;
    public float Stamina => State ? State.Stamina : 100f;
    public float MaxStamina => State ? State.MaxStamina : 100f;
    public float Mental => State ? State.Mental : 100f;
    public float Ecstasy => State ? State.Ecstasy : 0f;
    public float Moisture => State ? State.Moisture : 0f;
    public float HeartRate => State ? State.HeartRate : 70f;
    public float Rp => State ? State.RpBonus : 0f;
    public float Bareyasusa => State ? State.Bareyasusa : 0f;
    public int Life => State ? State.Life : 3;

    void Awake() {
        Instance = this;
        CharacterController = GetComponent<CharacterController>();
        if(!PlayerAvatarObjectReferencer) PlayerAvatarObjectReferencer = GetComponentInChildren<PlayerAvatarObjectReferencer>(true);
        if(!BodyCameraObject) {
            var body = GetComponentsInChildren<Transform>(true);
            foreach(var t in body) if(t.name == "BodyCamera") { BodyCameraObject = t.gameObject; break; }
        }
    }

    void OnDestroy() { if(Instance == this) Instance = null; }

    public void Initialize() { Initialize(null); }

    // Mirrors InGameManager::Start 0x1804b5b2c: prepares locomotion, cameras and avatar references for the spawned player.
    public void Initialize(Transform spawn) {
        if(!CharacterController) CharacterController = GetComponent<CharacterController>();
        if(!State) State = GetComponent<PlayerStateModel>();
        if(!State) State = gameObject.AddComponent<PlayerStateModel>();
        if(!Locomotion) Locomotion = GetComponent<PlayerLocomotion>();
        if(!Locomotion) Locomotion = gameObject.AddComponent<PlayerLocomotion>();
        Locomotion.Initialize(this);
        if(!PlayerAvatarObjectReferencer) PlayerAvatarObjectReferencer = GetComponentInChildren<PlayerAvatarObjectReferencer>(true);
        if(PlayerAvatarObjectReferencer) Avatar = PlayerAvatarObjectReferencer.transform;
        FirstPersonCamera = GetComponentInChildren<FPCameraController>(true);
        if(FirstPersonCamera) FirstPersonCamera.Initialize(this);
        Pca = PlayerClassAccessor.Create(this);
        var gear = GetComponent<GearInventory>();
        if(!gear) gear = gameObject.AddComponent<GearInventory>();
        gear.Bind(this);
        foreach(var garment in GetComponentsInChildren<GarmentController>(true)) garment.Initialize(Pca);
        var param = GetComponentInChildren<PlayerAnimationParameter>(true);
        if(param) param.Bind(this);
        var receiver = GetComponentInChildren<PlayerAnimationReceiver>(true);
        if(receiver) receiver.Bind(this);
        if(spawn) {
            Warp(spawn.position, spawn.rotation);
        } else {
            Locomotion.ResetVertical();
        }
        var baseCam = FindObjectOfType<BaseCameraController>();
        if(baseCam) baseCam.Initialize(this, baseCam.thirdPersonCamera, FirstPersonCamera, baseCam.inventoryCameraController);
        IsInitialized = true;
    }

    public void Warp(Vector3 position) { Warp(position, transform.rotation); }

    public void Warp(Vector3 position, Quaternion rotation) {
        bool was = CharacterController ? CharacterController.enabled : false;
        if(CharacterController) CharacterController.enabled = false;
        transform.SetPositionAndRotation(position, Quaternion.Euler(0f, rotation.eulerAngles.y, 0f));
        if(CharacterController) CharacterController.enabled = was || CharacterController.enabled;
        if(Locomotion) {
            Locomotion.SetYaw(rotation.eulerAngles.y);
            Locomotion.ResetVertical();
        }
    }

    void Update() {
        if(!State) return;
        float dt = Time.deltaTime;
        State.PlayTime += dt;
        bool running = Locomotion && Locomotion.IsRunning && Locomotion.CurrentMoveSpeed > 0.1f;
        State.IsCrouch = Locomotion && Locomotion.IsCrouching;
        State.IsDash = running;
        State.IsStrafe = Locomotion && Locomotion.IsStrafe;
        if(running) State.Stamina = Mathf.Max(0f, State.Stamina - 8f * dt);
        else State.Stamina = Mathf.Min(State.MaxStamina, State.Stamina + 12f * dt);
        float targetRate = 70f + (running ? 40f : 0f) + (State.Ecstasy * 0.5f);
        State.HeartRate = Mathf.MoveTowards(State.HeartRate, targetRate, 25f * dt);
        State.Ecstasy = Mathf.Clamp(State.Ecstasy, 0f, 100f);
        State.Moisture = Mathf.Clamp(State.Moisture, 0f, 100f);
        State.Mental = Mathf.Clamp(State.Mental, 0f, State.MaxMental);
        State.Bareyasusa = Mathf.Clamp(State.Bareyasusa, 0f, 100f);
        if(State.Mental <= 0f && State.Life > 0 && PlayerState == 0) {
            PlayerState = 1;
            OnGameOverEvent();
        }
    }

    // Called by damage/penalty sources (native mental damage path); triggers game over when mental reaches zero.
    public void AddMental(float delta) {
        if(!State) return;
        State.Mental = Mathf.Clamp(State.Mental + delta, 0f, State.MaxMental);
    }

    public void AddEcstasy(float delta) {
        if(!State) return;
        State.Ecstasy = Mathf.Clamp(State.Ecstasy + delta, 0f, 100f);
    }

    public void AddRp(float delta) {
        if(!State) return;
        State.RpBonus += delta;
        State.RpBonusInt = Mathf.Floor(State.RpBonus);
    }

    public void OnGameOverEvent() {
        var ui = ExposureUnnoticed2.Object3D.IngameManager.InGameUiManager.Instance;
        if(ui) ui.OnGameOver();
    }
}
}

