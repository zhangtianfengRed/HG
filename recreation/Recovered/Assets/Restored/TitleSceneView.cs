using UnityEngine;
using UnityEngine.EventSystems;
using TMPro;
using ExposureUnnoticed2.ObjectTitle;
using ExposureUnnoticed2.Object3D.IngameManager;
using ExposureUnnoticed2.ObjectUI.SelectDifficultyPanel;
using ExposureUnnoticed2.ObjectUI.SelectSexOptionPanel;
using ExposureUnnoticed2.ObjectUI.ChooseDildoPanelView;
using Common.CommonUI;
namespace ExposureUnnoticed2.Scripts.UI {
public class TitleSceneView:MonoBehaviour {
    public GameObject teamNameJp,teamNameGlobal,continueButton,normalBackground,wideBackground,blackCensorParent,blackCensorParent2,demoObject;
    public GameObject[] logos;
    public Transform popupTransform;
    public AudioSource bgm;
    public IntroAnimationController IntroAnimationController;
    public UnityEngine.Audio.AudioMixer audioMixer;
    public int IsEndLoadCount;
    public static TitleSceneView Instance{get;private set;}
    static bool played;
    // SystemManager::.cctor 1804daac3. No edition overrides.
    public static readonly bool IsTrial=true;
    public static bool AnsweredFirstSexOption;
    public bool IsOpenChild{get;private set;}
    public bool AtTitle{get;private set;}
    void Awake(){
        Instance=this;
        IntroAnimationController.gameObject.SetActive(true);
        demoObject.SetActive(IsTrial);
        // No save backend attached. Never read or write release saves.
        continueButton.SetActive(false);
        teamNameJp.SetActive(CommonTextView.Language==0);
        teamNameGlobal.SetActive(CommonTextView.Language!=0);
        RefreshLogo();
        if(played)IntroAnimationController.Cancel();
        played=true;
        // Exported input action references do not provide a working editor device map.
        var ev=FindObjectOfType<EventSystem>();
        if(ev){
            foreach(var m in ev.GetComponents<BaseInputModule>())m.enabled=false;
            ev.gameObject.AddComponent<StandaloneInputModule>();
        }
    }
    public void RefreshLogo(){
        int lang=CommonTextView.Language;
        for(int i=0;i<logos.Length;i++)logos[i].SetActive(lang==i);
        if(lang>=5)logos[1].SetActive(true);
    }
    void Update(){
        if(!AtTitle&&IntroAnimationController.StartTitle){
            AtTitle=true;
            if(bgm&&bgm.clip)bgm.Play();
        }
    }
    public void OnReturn(){IsOpenChild=false;}
    public void OnClickLanguage(){
        if(IsOpenChild)return;
        IsOpenChild=true;
        AssetReferencer.Open<ChooseLanguageView>(AssetReferencer.Catalog.ChooseLanguagePanel,popupTransform).closed=OnReturn;
    }
    public void OnClickNewGame(){
        if(IsOpenChild)return;
        IsOpenChild=true;
        if(AnsweredFirstSexOption||IsTrial)OpenDifficulty();
        else AssetReferencer.Open<SelectSexOptionPanelView>(AssetReferencer.Catalog.SelectSexOptionPanel,popupTransform).Initialize(OpenDifficulty,OnReturn);
    }
    public void OpenDifficulty(){
        AssetReferencer.Open<SelectDifficultyPanelView>(AssetReferencer.Catalog.SelectDifficultyPanel,popupTransform).Initialize(OnReturn);
    }
    void OnDestroy(){if(Instance==this)Instance=null;}
}
}

