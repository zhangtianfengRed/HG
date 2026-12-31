using UnityEngine;

namespace ExposureUnnoticed2.Object3D.UIPlayer {
// UiPlayer object in the scenes (script id -622942002). Native Initialize (0x18060df90) instantiates
// AssetReferencer.UiPlayer (SimpleManustia.prefab) under parent, binds Animator + UiPlayerAbsorbAnimationEvent and
// hides contentParent; ShowPose sets the PoseId/Trans animator parameters; Show/Hide toggle contentParent.
public class UiPlayerController : MonoBehaviour {
    public static UiPlayerController Instance {get; private set;}
    public GameObject contentParent;
    public Transform parent;
    public GameObject PlayerSource {get; private set;}
    public GameObject InstanceObject {get; private set;}
    public Animator UiPlayerAnimator {get; private set;}
    public UiPlayerAbsorbAnimationEvent UiPlayer {get; private set;}
    public int PoseId;
    public int Trans;

    void Awake() { Instance = this; }
    void OnDestroy() { if(Instance == this) Instance = null; Dispose(); }

    public void Initialize() {
        Instance = this;
        var catalog = ExposureUnnoticed2.Object3D.IngameManager.AssetReferencer.Catalog;
        if(!catalog || !catalog.UiPlayer || !parent) return;
        if(InstanceObject) return;
        InstanceObject = Instantiate(catalog.UiPlayer, parent);
        InstanceObject.name = "UiPlayer(Clone)";
        InstanceObject.transform.localPosition = Vector3.zero;
        InstanceObject.transform.localRotation = Quaternion.identity;
        UiPlayerAnimator = InstanceObject.GetComponent<Animator>();
        if(!UiPlayerAnimator) UiPlayerAnimator = InstanceObject.GetComponentInChildren<Animator>(true);
        UiPlayer = InstanceObject.GetComponentInChildren<UiPlayerAbsorbAnimationEvent>(true);
        if(contentParent) contentParent.SetActive(false);
    }

    public void Dispose() {
        if(InstanceObject) {
            Destroy(InstanceObject);
            InstanceObject = null;
        }
    }

    static bool Has(Animator a, int hash) {
        if(!a) return false;
        foreach(var p in a.parameters) if(p.nameHash == hash) return true;
        return false;
    }

    public void Show() {
        if(!InstanceObject) Initialize();
        if(contentParent) contentParent.SetActive(true);
    }

    public void Hide() {
        if(contentParent) contentParent.SetActive(false);
    }

    public void ShowPose(int poseId) {
        PoseId = poseId;
        Show();
        if(!UiPlayerAnimator) return;
        int h = Animator.StringToHash("PoseId");
        if(Has(UiPlayerAnimator, h)) UiPlayerAnimator.SetInteger(h, poseId);
    }

    public void ShowTrans(int trans) {
        Trans = trans;
        Show();
        if(!UiPlayerAnimator) return;
        int h = Animator.StringToHash("Trans");
        if(Has(UiPlayerAnimator, h)) UiPlayerAnimator.SetInteger(h, trans);
    }

    public bool IsShown => contentParent && contentParent.activeSelf;

    public void BindPlayer(GameObject player) { PlayerSource = player; }
}
}
