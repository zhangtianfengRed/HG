using UnityEngine;
using ExposureUnnoticed2.Object3D.InteractArea;

namespace ExposureUnnoticed2.Object3D.ScenePlops.PinponDoor {
// Native PinponDoorController: door with pinpon sound + reaction NPC (isMirror, interactAreaController, npcParent).
public class PinponDoorController : MonoBehaviour {
    public bool isMirror = true;
    public InteractAreaController interactAreaController;
    public Transform npcParent;
    public bool IsOpened {get; private set;}

    public void Open() {
        IsOpened = true;
        var sm = ExposureUnnoticed2.Scripts.Sound.InGameSoundManager.Instance;
        if(sm) sm.PlaySeByType(47, transform);
        var npc = FindObjectOfType<ExposureUnnoticed2.Object3D.NPC.Script.PinponNpcManager>();
        if(npc) npc.Spawn();
    }

    public void Close() { IsOpened = false; }
}
}
