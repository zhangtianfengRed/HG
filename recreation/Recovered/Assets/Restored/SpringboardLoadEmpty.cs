using UnityEngine;
using UnityEngine.SceneManagement;
using ExposureUnnoticed2.Object3D.IngameManager;
using ExposureUnnoticed2.Scripts.Save;

namespace ExposureUnnoticed2.Scripts.OtherScene {
public class SpringboardLoadEmpty : MonoBehaviour {
    public static bool IsPathSpringboardOnce;
    public static int CurrentStageType, DifficultType;
    public static int LoadSlot = -1;

    void Start() {
        Time.timeScale = 1;
        IsPathSpringboardOnce = true;
        if(LoadSlot >= 0) {
            SaveSystem.CurrentSlot = LoadSlot;
            if(SaveSystem.Current == null || SaveSystem.Current.slot != LoadSlot) SaveSystem.Current = SaveSystem.Load(LoadSlot);
            if(SaveSystem.Current != null) {
                CurrentStageType = SaveSystem.Current.stageType;
                DifficultType = SaveSystem.Current.difficulty;
            }
        }
        string scene = AssetReferencer.Catalog.MStage.Get(CurrentStageType).SceneName;
        Debug.Log("Springboard destination " + scene);
        SceneManager.LoadScene(scene);
    }
}
}
