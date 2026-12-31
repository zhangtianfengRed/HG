using UnityEngine;

namespace ExposureUnnoticed2.Object3D.Camera {
// MainCamera controller (scene script id -1422117798). Native Initialize (0x1804775a0) stores player, state model,
// third-person / first-person / inventory camera controllers and the Camera; OnLateUpdate switches between views.
public class BaseCameraController : MonoBehaviour {
    public enum ViewMode { FirstPerson, ThirdPerson, Inventory }
    public static BaseCameraController Instance {get; private set;}
    public TPCameraController thirdPersonCamera;
    public FPCameraController firstPersonCamera;
    public InventoryCameraController inventoryCameraController;
    public UnityEngine.Camera Cam {get; private set;}
    public ExposureUnnoticed2.Object3D.Player.Scripts.PlayerController Player {get; private set;}
    public ExposureUnnoticed2.Object3D.Player.Scripts.PlayerStateModel playerStateModel;
    public bool IsLockCamera {get; set;}
    public bool IsActiveInventoryCamera {get; set;}
    public ViewMode Mode {get; private set;} = ViewMode.FirstPerson;
    public bool IsFirstPerson => Mode == ViewMode.FirstPerson;
    public bool IsThirdPerson => Mode == ViewMode.ThirdPerson;
    public bool IsInventory => Mode == ViewMode.Inventory;
    public int fpsCameraMask = ~0;
    public int tpsCameraMask = ~0;

    void Awake() {
        Instance = this;
        Cam = GetComponent<UnityEngine.Camera>();
    }

    void OnDestroy() { if(Instance == this) Instance = null; }

    public void Initialize(ExposureUnnoticed2.Object3D.Player.Scripts.PlayerController player) {
        Initialize(player, thirdPersonCamera, firstPersonCamera, inventoryCameraController);
    }

    public void Initialize(ExposureUnnoticed2.Object3D.Player.Scripts.PlayerController player, TPCameraController tps, FPCameraController fps, InventoryCameraController inv) {
        Player = player;
        if(tps) thirdPersonCamera = tps;
        if(fps) firstPersonCamera = fps;
        if(inv) inventoryCameraController = inv;
        if(!Cam) Cam = GetComponent<UnityEngine.Camera>();
        if(Player) playerStateModel = Player.State;
        if(thirdPersonCamera) thirdPersonCamera.Initialize(Player, this);
        if(firstPersonCamera) firstPersonCamera.Initialize(Player);
        if(inventoryCameraController) inventoryCameraController.Initialize(Player, this);
        Mode = ViewMode.FirstPerson;
        IsActiveInventoryCamera = false;
        ApplyMasks();
    }

    void ApplyMasks() {
        if(!Cam) return;
        if(Mode == ViewMode.ThirdPerson) Cam.cullingMask = tpsCameraMask;
        else Cam.cullingMask = fpsCameraMask;
    }

    public void SetInventoryCamera(bool active) {
        IsActiveInventoryCamera = active;
        if(active) Mode = ViewMode.Inventory;
        else if(Mode == ViewMode.Inventory) Mode = ViewMode.FirstPerson;
        if(inventoryCameraController) inventoryCameraController.OnActiveCamera(active);
        ApplyMasks();
    }

    public void SetInventoryCamera() { SetInventoryCamera(!IsActiveInventoryCamera); }

    public void SetThirdPerson(bool thirdPerson) {
        Mode = thirdPerson ? ViewMode.ThirdPerson : ViewMode.FirstPerson;
        if(Mode == ViewMode.ThirdPerson && thirdPersonCamera) thirdPersonCamera.OnChangeThirdPersonView();
        ApplyMasks();
    }

    public void ToggleView() { SetThirdPerson(Mode != ViewMode.ThirdPerson); }

    public bool IsStrafe() {
        if(!playerStateModel && Player) playerStateModel = Player.State;
        return playerStateModel && playerStateModel.IsStrafe;
    }

    // Native TransStrafe / TransNotStrafe: switch between third-person strafe and normal first-person view.
    public void TransStrafe() { SetThirdPerson(true); }
    public void TransNotStrafe() { SetThirdPerson(false); }

    public void SetDirectCameraFOV(float fov) { if(Cam) Cam.fieldOfView = fov; }

    public void SetTpsCullingMask() { if(Cam) Cam.cullingMask = tpsCameraMask; }

    void LateUpdate() { OnLateUpdate(); }

    public void OnLateUpdate() {
        if(!Player) {
            Player = ExposureUnnoticed2.Object3D.Player.Scripts.PlayerController.Instance;
            if(!Player) return;
            if(!playerStateModel) playerStateModel = Player.State;
            if(thirdPersonCamera && !thirdPersonCamera.player) thirdPersonCamera.Initialize(Player, this);
            if(inventoryCameraController && !inventoryCameraController.player) inventoryCameraController.Initialize(Player, this);
            if(firstPersonCamera && !firstPersonCamera.Owner) firstPersonCamera.Initialize(Player);
        }
        if(IsLockCamera) return;
        if(IsActiveInventoryCamera && inventoryCameraController) {
            inventoryCameraController.OnLateUpdate();
            return;
        }
        if(Mode == ViewMode.ThirdPerson && thirdPersonCamera) {
            thirdPersonCamera.OnLateUpdate();
            return;
        }
        if(firstPersonCamera) firstPersonCamera.ApplyTo(Cam, Time.deltaTime);
    }
}
}
