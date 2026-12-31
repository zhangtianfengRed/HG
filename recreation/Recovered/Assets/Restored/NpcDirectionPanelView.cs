using System.Collections.Generic;
using UnityEngine;

namespace ExposureUnnoticed2.ObjectUI.InGame.NpcDirectIconPanel {
// Native NpcDirectionPanelView: spawns arrowPrefab instances pointing at nearby strange NPCs (simplified pool).
public class NpcDirectionPanelView : MonoBehaviour {
    public static NpcDirectionPanelView Instance {get; private set;}
    public GameObject arrowPrefab;
    readonly List<GameObject> arrows = new List<GameObject>();

    void Awake() { Instance = this; }
    void OnDestroy() { if(Instance == this) Instance = null; }

    public GameObject GetArrow(int index) {
        while(arrows.Count <= index) {
            if(!arrowPrefab) return null;
            var go = Instantiate(arrowPrefab, transform);
            go.SetActive(false);
            arrows.Add(go);
        }
        return arrows[index];
    }
}
}
