using System;
using System.IO;
using UnityEngine;

namespace ExposureUnnoticed2.Scripts.Save {
// Local JSON save backend for the recovered project (replaces the missing ES3 runtime). Files are stored under
// Application.persistentDataPath/RecoveredSaves/slotN.json, never in the original release save location.
[Serializable]
public class SaveData {
    public int slot;
    public int gearVersion, clothesA, clothesB, exposeExp;
    public int[] itemCounts;
    public float pendingMoisture;
    public bool hasDrop;
    public Vector3 dropPosition;
    public int difficulty = 2;
    public int stageType;
    public float playTime;
    public float rp;
    public float mental = 100f;
    public float stamina = 100f;
    public float ecstasy;
    public float moisture;
    public int life = 3;
    public int rank = 1;
    public bool isTrial;
    public string sceneName = "";
    public string savedAt = "";
}

public static class SaveSystem {
    public static SaveData Current;
    public static int CurrentSlot = -1;

    static readonly string testRun = Guid.NewGuid().ToString("N");
    public static string DirectoryPath => Application.isEditor && Application.isBatchMode
        ? Path.Combine(Application.temporaryCachePath,"GearTrials",testRun)
        : Path.Combine(Application.persistentDataPath, "RecoveredSaves");
    public static string PathFor(int slot) => Path.Combine(DirectoryPath, "slot" + slot + ".json");
    public static bool Exists(int slot) => slot >= 0 && File.Exists(PathFor(slot));

    public static SaveData Load(int slot) {
        try {
            if(!Exists(slot)) return null;
            var data = JsonUtility.FromJson<SaveData>(File.ReadAllText(PathFor(slot)));
            if(data == null) return null;
            data.slot = slot;
            return data;
        } catch(Exception e) {
            Debug.LogWarning("SaveSystem.Load failed: " + e.Message);
            return null;
        }
    }

    public static bool Save(SaveData data) {
        if(data == null || data.slot < 0) return false;
        try {
            Directory.CreateDirectory(DirectoryPath);
            data.savedAt = DateTime.Now.ToString("yyyy/MM/dd HH:mm");
            File.WriteAllText(PathFor(data.slot), JsonUtility.ToJson(data, true));
            return true;
        } catch(Exception e) {
            Debug.LogWarning("SaveSystem.Save failed: " + e.Message);
            return false;
        }
    }

    public static void Delete(int slot) {
        try { if(Exists(slot)) File.Delete(PathFor(slot)); } catch(Exception e) { Debug.LogWarning("SaveSystem.Delete failed: " + e.Message); }
    }

    public static SaveData Capture() {
        var d = Current ?? new SaveData();
        var pc = ExposureUnnoticed2.Object3D.Player.Scripts.PlayerController.Instance;
        if(pc && pc.State) {
            d.playTime = pc.State.PlayTime;
            d.rp = pc.State.RpBonus;
            d.mental = pc.State.Mental;
            d.stamina = pc.State.Stamina;
            d.ecstasy = pc.State.Ecstasy;
            d.moisture = pc.State.Moisture;
            d.life = pc.State.Life;
            d.rank = pc.State.Rank;
            pc.GetComponent<GearInventory>()?.Capture(d);
        }
        var stage = ExposureUnnoticed2.Scripts.InGame.StageController.Instance;
        if(stage) {
            d.stageType = stage.StageType;
            if(stage.CurrentStageRecord) d.sceneName = stage.CurrentStageRecord.SceneName;
        }
        if(string.IsNullOrEmpty(d.sceneName)) d.sceneName = UnityEngine.SceneManagement.SceneManager.GetActiveScene().name;
        d.slot = CurrentSlot;
        d.isTrial = ExposureUnnoticed2.Scripts.UI.TitleSceneView.IsTrial;
        return d;
    }

    public static bool SaveCurrent() {
        if(CurrentSlot < 0) return false;
        var d = Capture();
        Current = d;
        return Save(d);
    }

    public static void ApplyToPlayer(ExposureUnnoticed2.Object3D.Player.Scripts.PlayerController pc) {
        if(!pc || !pc.State || Current == null) return;
        var s = Current;
        pc.GetComponent<GearInventory>()?.Restore(s);
        pc.State.PlayTime = s.playTime;
        pc.State.RpBonus = s.rp;
        pc.State.RpBonusInt = Mathf.Floor(s.rp);
        pc.State.Mental = s.mental;
        pc.State.Stamina = s.stamina;
        pc.State.Ecstasy = s.ecstasy;
        pc.State.Moisture = s.moisture;
        pc.State.Life = s.life;
        pc.State.Rank = Mathf.Max(1, s.rank);
    }
}
}


