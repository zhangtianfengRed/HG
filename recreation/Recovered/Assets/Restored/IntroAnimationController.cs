using UnityEngine;
using ExposureUnnoticed2.Scripts.UI;
namespace ExposureUnnoticed2.ObjectTitle {
public class IntroAnimationController:MonoBehaviour {
    public bool StartTitle{get;private set;}
    Animator animator;
    int phase;
    void Awake(){animator=GetComponent<Animator>();}
    public void OnShowName(){phase=1;}
    public void OnStartFadeOut(){if(phase==1){phase=2;animator.SetTrigger("End");}}
    public void OnEndFadeOut(){phase=3;}
    public void OnEndFadeInTitle(){Cancel();}
    public void Cancel(){StartTitle=true;gameObject.SetActive(false);}
    // 18060cb90. Input adapter for LeftClick, Cancel and UIDecide.
    void Update(){
        if(phase==1&&(Input.GetMouseButtonDown(0)||Input.GetKeyDown(KeyCode.Escape)||Input.GetKeyDown(KeyCode.Return)))OnStartFadeOut();
        if(phase==3&&TitleSceneView.Instance&&TitleSceneView.Instance.IsEndLoadCount>=0){
            animator.SetTrigger("TransTitle");phase=4;
        }
    }
}
}
