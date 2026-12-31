using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using ExposureUnnoticed2.Scripts.Mission;

namespace ExposureUnnoticed2.ObjectUI.InGame.MissionPanel {
// Native MissionPanelView: instantiates mission items from MissionManager under itemParent; NoMission icon toggles.
public class MissionPanelView : MonoBehaviour {
    public GameObject dummyItemPrefab;
    public GameObject itemPrefab;
    public GameObject droneItemPrefab;
    public GameObject randomItemPrefab;
    public Transform itemParent;
    public VerticalLayoutGroup dummyItemViewParent;
    public MissionManager missionManager;
    readonly Dictionary<string, MissionItemPanelView> itemViewDict = new Dictionary<string, MissionItemPanelView>();
    public GameObject noMissionIcon;
    public int maxVisibleItems = 3;

    void OnEnable() {
        if(missionManager) missionManager.OnChanged += Refresh;
        Refresh();
    }

    void OnDisable() {
        if(missionManager) missionManager.OnChanged -= Refresh;
    }

    public void Refresh() {
        if(!missionManager) missionManager = MissionManager.Instance;
        if(!missionManager) missionManager = MissionManager.Ensure();
        if(!itemParent) itemParent = transform;
        var active = missionManager.MissionList.FindAll(m => !m.IsComplete);
        if(noMissionIcon) noMissionIcon.SetActive(active.Count == 0);
        if(!itemPrefab) return;
        // remove stale views
        var keep = new HashSet<string>();
        for(int i = 0; i < active.Count && i < maxVisibleItems; i++) {
            var m = active[i];
            keep.Add(m.Name);
            if(!itemViewDict.TryGetValue(m.Name, out var view) || !view) {
                var go = Instantiate(itemPrefab, itemParent);
                go.SetActive(true);
                view = go.GetComponent<MissionItemPanelView>();
                if(!view) view = go.GetComponentInChildren<MissionItemPanelView>(true);
                itemViewDict[m.Name] = view;
            }
            if(view) {
                view.gameObject.SetActive(true);
                view.SetModel(new MissionAdapter(m));
            }
        }
        var remove = new List<string>();
        foreach(var kv in itemViewDict) if(!keep.Contains(kv.Key)) remove.Add(kv.Key);
        foreach(var k in remove) {
            if(itemViewDict[k]) Destroy(itemViewDict[k].gameObject);
            itemViewDict.Remove(k);
        }
    }

    public int ActiveItemCount => itemViewDict.Count;
    public bool HasNoMissionIconActive => noMissionIcon && noMissionIcon.activeSelf;

    class MissionAdapter : IMissionItemPanelModel {
        readonly MissionState m;
        public MissionAdapter(MissionState s) { m = s; }
        public string DisplayName => m.Name;
        public float Reward => m.Reward;
        public float RewardPerSecond => m.RewardPerSecond;
        public float Rate => m.Rate;
        public bool IsComplete => m.IsComplete;
        public bool IsPerSecond => m.IsPerSecond;
    }
}
}
