using UnityEngine;
using ExposureUnnoticed2.Scripts.UI;
using ExposureUnnoticed2.Scripts.Save;
using ExposureUnnoticed2.Scripts.OtherScene;

namespace ExposureUnnoticed2.ObjectUI.SaveDataSelectPanel {
public class ManualSavePanelView : MonoBehaviour {
    public GameObject itemPrefab;
    public Transform itemParent;
    public int Difficulty {get; private set;}
    System.Action cancel;

    public void Initialize(int difficulty, System.Action onCancel) {
        Difficulty = difficulty; cancel = onCancel;
        foreach(Transform child in itemParent) Destroy(child.gameObject);
        int count = TitleSceneView.IsTrial ? 1 : 20;
        for(int i = 0; i < count; i++) {
            var item = Instantiate(itemPrefab, itemParent, false).GetComponent<SaveSlotItemView>();
            var data = SaveSystem.Load(i);
            if(data != null) item.Initialize(data, i, OnClickSlot);
            else item.InitializeEmpty(i, OnClickSlot);
        }
    }

    bool loading;
    void LateUpdate() { if(Input.GetKeyDown(KeyCode.Escape)) OnClickClose(); }

    void OnClickSlot(int slot) {
        if(loading) return;
        loading = true;
        var data = SaveSystem.Load(slot);
        if(data != null) {
            // Continue an existing recovered save.
            SaveSystem.CurrentSlot = slot;
            SaveSystem.Current = data;
            SpringboardLoadEmpty.LoadSlot = slot;
            SpringboardLoadEmpty.CurrentStageType = data.stageType;
            SpringboardLoadEmpty.DifficultType = data.difficulty;
            Debug.Log("SaveSystem load slot " + slot + " stage=" + data.stageType + " difficulty=" + data.difficulty + " playTime=" + data.playTime);
        } else {
            // Fresh in-memory profile; created on first autosave.
            SaveSystem.CurrentSlot = slot;
            SaveSystem.Current = new SaveData {slot = slot, difficulty = Difficulty, stageType = 0, isTrial = TitleSceneView.IsTrial};
            SpringboardLoadEmpty.LoadSlot = slot;
            SpringboardLoadEmpty.CurrentStageType = 0;
            SpringboardLoadEmpty.DifficultType = Difficulty;
            Debug.Log("SaveSystem new slot " + slot + " difficulty=" + Difficulty);
        }
        UnityEngine.SceneManagement.SceneManager.LoadScene("SpringboardLoadEmpty");
    }

    public void OnClickClose() { cancel?.Invoke(); Destroy(gameObject); }
}
}
