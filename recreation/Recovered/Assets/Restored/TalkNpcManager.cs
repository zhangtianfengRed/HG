using UnityEngine;
using ExposureUnnoticed2.Object3D.NPC.Script;

namespace ExposureUnnoticed2.Object3D.ScenePlops.TalkPoint {
// Native TalkNpcManager: spawns talking NPC pairs at TalkPoint anchors.
public class TalkNpcManager : MonoBehaviour {
    public GameObject npcPrefab;
    public int maxTalkPairs = 2;
    public int SpawnedPairs {get; private set;}

    public void SpawnAt(TalkPoint point, int index) {
        if(!npcPrefab || !point) return;
        var npc = Instantiate(npcPrefab, point.GetPoint(0).position, point.GetPoint(0).rotation, transform);
        if(!npc.GetComponent<NpcController>()) npc.AddComponent<NpcController>();
        SpawnedPairs++;
    }
}
}
