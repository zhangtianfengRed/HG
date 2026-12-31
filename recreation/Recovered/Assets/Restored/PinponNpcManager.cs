using UnityEngine;
using ExposureUnnoticed2.Object3D.NPC.Script;

namespace ExposureUnnoticed2.Object3D.NPC.Script {
// Native PinponNpcManager: reaction NPC spawned at PinponDoorController.npcParent.
public class PinponNpcManager : MonoBehaviour {
    public GameObject npcPrefab;
    public Transform npcParent;
    public bool IsSpawned => npcParent && npcParent.childCount > 0;

    public GameObject Spawn() {
        if(!npcPrefab || !npcParent) return null;
        var go = Instantiate(npcPrefab, npcParent.position, npcParent.rotation, npcParent);
        if(!go.GetComponent<NpcController>()) go.AddComponent<NpcController>();
        return go;
    }
}
}
