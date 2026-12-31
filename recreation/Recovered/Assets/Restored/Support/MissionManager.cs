using System;
using System.Collections.Generic;
using UnityEngine;

namespace ExposureUnnoticed2.Scripts.Mission {
public class MissionState {
    public string Name;
    public float Reward;
    public float RewardPerSecond;
    public float Progress;
    public float Target = 1f;
    public bool IsComplete;
    public bool IsPerSecond;
    public float Rate => Target > 0f ? Mathf.Clamp01(Progress / Target) : 0f;
}

// Native ExposureUnnoticed2.Scripts.Mission.MissionManager (MissionList/MissionDict). The MMission master table has not
// been decoded; missions are tracked at runtime and fed by MissionAreaController/events.
public class MissionManager : MonoBehaviour {
    public static MissionManager Instance {get; private set;}
    public readonly List<MissionState> MissionList = new List<MissionState>();
    readonly Dictionary<string, MissionState> MissionDict = new Dictionary<string, MissionState>();
    public event Action OnChanged;

    void Awake() { Instance = this; }
    void OnDestroy() { if(Instance == this) Instance = null; }

    public static MissionManager Ensure() {
        if(Instance) return Instance;
        var go = new GameObject("MissionManager");
        Instance = go.AddComponent<MissionManager>();
        return Instance;
    }

    public MissionState StartMission(string name, float reward, float target = 1f, bool perSecond = false, float rewardPerSecond = 0f) {
        if(MissionDict.TryGetValue(name, out var existing)) return existing;
        var m = new MissionState {Name = name, Reward = reward, Target = Mathf.Max(0.0001f, target), IsPerSecond = perSecond, RewardPerSecond = rewardPerSecond};
        MissionList.Add(m);
        MissionDict[name] = m;
        OnChanged?.Invoke();
        return m;
    }

    public void Advance(string name, float amount) {
        if(!MissionDict.TryGetValue(name, out var m) || m.IsComplete) return;
        m.Progress += amount;
        if(m.Progress >= m.Target) {
            m.Progress = m.Target;
            m.IsComplete = true;
            var p = ExposureUnnoticed2.Object3D.Player.Scripts.PlayerController.Instance;
            if(p) p.AddRp(m.Reward);
            var ui = ExposureUnnoticed2.Object3D.IngameManager.InGameUiManager.Instance;
            if(ui) ui.OnMissionComplete(m);
        }
        OnChanged?.Invoke();
    }

    public void CompleteMission(string name) { Advance(name, 1e9f); }
    public void Clear() { MissionList.Clear(); MissionDict.Clear(); OnChanged?.Invoke(); }
    public bool HasActiveMissions => MissionList.Exists(m => !m.IsComplete);
}
}
