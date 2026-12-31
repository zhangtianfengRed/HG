using UnityEngine;
using ExposureUnnoticed2.Object3D.Player.Scripts;
using ExposureUnnoticed2.Object3D.InteractArea;
using ExposureUnnoticed2.Scripts.InGame;
namespace ExposureUnnoticed2.Object3D.ScenePlops.BuyMachine {
public class BuyMachineController : MonoBehaviour {
    bool available=true;
    InteractAreaController area;
    void Start() {
        area=GetComponentInChildren<InteractAreaController>(true);
        if(area) area.onInteract+=Buy;
    }
    void OnDestroy() { if(area) area.onInteract-=Buy; }
    public void OnChangeTime() => available=true;
    public void Buy() {
        var pc=PlayerController.Instance;
        if(available && pc && pc.GetComponent<GearInventory>().TryBuyWater()) available=false;
    }
}
}
