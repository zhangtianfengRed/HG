using UnityEngine;
using TMPro;
using Common.CommonUI;
using ExposureUnnoticed2.Scripts.Save;

namespace ExposureUnnoticed2.ObjectUI.SaveDataSelectPanel {
public class SaveSlotItemView : MonoBehaviour {
    public UnityEngine.UI.Image screenShot;
    public TextMeshProUGUI typeNameText, dateText, difficultText, playTimeText;
    public CanvasGroup emitCanvasGroup;
    System.Action<int> click;
    int slot;
    static readonly string[] difficultNames = {"casual", "easy2", "original", "real"};

    public void InitializeEmpty(int index, System.Action<int> onClick) {
        slot = index; click = onClick;
        if(typeNameText) typeNameText.text = CommonTextView.Translate("ui_load_empty_data", typeNameText.text);
        if(dateText) dateText.gameObject.SetActive(false);
        if(difficultText) difficultText.gameObject.SetActive(false);
        if(playTimeText) playTimeText.gameObject.SetActive(false);
    }

    public void Initialize(SaveData data, int index, System.Action<int> onClick) {
        slot = index; click = onClick;
        if(data == null) { InitializeEmpty(index, onClick); return; }
        if(typeNameText) typeNameText.text = CommonTextView.Translate("ui_load_data", typeNameText.text);
        if(dateText) { dateText.gameObject.SetActive(true); dateText.text = data.savedAt; }
        if(difficultText) {
            difficultText.gameObject.SetActive(true);
            int d = Mathf.Clamp(data.difficulty, 0, difficultNames.Length - 1);
            difficultText.text = CommonTextView.Translate("ui_difficulty_" + difficultNames[d], difficultText.text);
        }
        if(playTimeText) {
            playTimeText.gameObject.SetActive(true);
            int sec = Mathf.FloorToInt(data.playTime);
            playTimeText.text = (sec / 3600).ToString("00") + ":" + (sec / 60 % 60).ToString("00") + ":" + (sec % 60).ToString("00");
        }
    }

    public void OnClick() { click?.Invoke(slot); }
}
}
