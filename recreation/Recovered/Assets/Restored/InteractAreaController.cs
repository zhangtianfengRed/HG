using System.Collections.Generic;
using UnityEngine;

namespace ExposureUnnoticed2.Object3D.InteractArea {
// Shared by scene interact areas and the DildoFloor/DildoWall prefabs of the models bundle (bundle script GUID
// 7dfeb8204a18971e2b6ddec000def583). Native fields: type (InteractType), ringEffect, CanInteractWithAction,
// isInArea, onInteract, overrideInteractPanelText. Trigger volumes register the player and expose the prompt.
public class InteractAreaController : MonoBehaviour {
    public static readonly List<InteractAreaController> ActiveAreas = new List<InteractAreaController>();
    public int type;
    public GameObject ringEffect;
    public bool CanInteractWithAction {get; set;}
    public bool isInArea;
    public bool isInteracting;
    public string overrideInteractPanelText;
    public Vector3 VectorParam {get; set;}
    public int IntParam {get; set;}
    public bool BoolParam {get; set;}
    public System.Action onInteract;
    public bool PlayerInRange {get; private set;}

    public string PromptText => !string.IsNullOrEmpty(overrideInteractPanelText) ? overrideInteractPanelText : ExposureUnnoticed2.Scripts.Base.InteractLabels.Label(type);

    void OnEnable() { if(!ActiveAreas.Contains(this)) ActiveAreas.Add(this); }
    void OnDisable() {
        ActiveAreas.Remove(this);
        PlayerInRange = false;
        isInArea = false;
        if(ringEffect) ringEffect.SetActive(false);
    }

    bool IsPlayer(Collider other) {
        if(!other) return false;
        return other.GetComponentInParent<ExposureUnnoticed2.Object3D.Player.Scripts.PlayerController>() != null;
    }

    public void OnTriggerEnter(Collider other) {
        if(!IsPlayer(other)) return;
        PlayerInRange = true;
        isInArea = true;
        if(ringEffect) ringEffect.SetActive(true);
    }

    public void OnTriggerExit(Collider other) {
        if(!IsPlayer(other)) return;
        PlayerInRange = false;
        isInArea = false;
        if(ringEffect) ringEffect.SetActive(false);
    }

    public void Interact() {
        if(isInteracting) return;
        isInteracting = true;
        onInteract?.Invoke();
        var ui = ExposureUnnoticed2.Object3D.IngameManager.InGameUiManager.Instance;
        if(ui) ui.OnInteract(this);
        isInteracting = false;
    }
}
}
