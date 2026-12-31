using System.Collections.Generic;
using UnityEngine;

namespace ExposureUnnoticed2.Scripts.InGame {
// Native StageRandomPositionManager: random spawn points among children while excluding noSpawnRange around the player.
public class StageRandomPositionManager : MonoBehaviour {
    public float noSpawnRange = 27.9f;
    readonly List<Vector3> childPositionList = new List<Vector3>();

    void Awake() {
        foreach(Transform t in transform) childPositionList.Add(t.position);
    }

    public bool TryGetRandomPosition(Vector3 avoidPosition, out Vector3 result) {
        result = transform.position;
        if(childPositionList.Count == 0) return false;
        for(int attempt = 0; attempt < 16; attempt++) {
            var p = childPositionList[Random.Range(0, childPositionList.Count)];
            if(Vector3.Distance(p, avoidPosition) >= noSpawnRange) { result = p; return true; }
        }
        result = childPositionList[Random.Range(0, childPositionList.Count)];
        return true;
    }
}
}
