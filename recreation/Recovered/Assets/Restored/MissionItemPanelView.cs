using Common.CommonUI.CommonGauge;
using TMPro;
using UnityEngine;

namespace ExposureUnnoticed2.ObjectUI.InGame.MissionPanel {
public interface IMissionItemPanelModel {
    string DisplayName {get;}
    float Reward {get;}
    float RewardPerSecond {get;}
    float Rate {get;}
    bool IsComplete {get;}
    bool IsPerSecond {get;}
}

// Native MissionItemPanelView: name/reward/complete texts + gauge/continueGauge, per-second reward readout.
public class MissionItemPanelView : MonoBehaviour {
    public TextMeshProUGUI name;
    public TextMeshProUGUI rewardText;
    public TextMeshProUGUI rewardPerSecText;
    public TextMeshProUGUI completeText;
    public GaugeFillView gauge;
    public GaugeView continueGauge;
    public Transform dummyView;
    public IMissionItemPanelModel mission;
    public Animator animator;

    public void SetModel(IMissionItemPanelModel model) {
        mission = model;
        if(model == null) return;
        if(name) name.text = model.DisplayName;
        if(rewardText) rewardText.text = Mathf.RoundToInt(model.Reward).ToString();
        if(rewardPerSecText) {
            rewardPerSecText.gameObject.SetActive(model.IsPerSecond);
            if(model.IsPerSecond) rewardPerSecText.text = "+" + Mathf.RoundToInt(model.RewardPerSecond) + "/s";
        }
        if(completeText) completeText.gameObject.SetActive(model.IsComplete);
        if(gauge) gauge.SetValue(model.Rate);
        if(continueGauge) continueGauge.SetValue(model.Rate);
    }
}
}
