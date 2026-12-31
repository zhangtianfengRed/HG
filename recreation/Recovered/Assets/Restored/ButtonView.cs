using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;
using TMPro;
namespace HadakaCoat.ObjectsUi.Common.Button {
public class ButtonView:MonoBehaviour,IPointerEnterHandler,IPointerExitHandler {
    public int seType;
    public bool canHighlighting;
    public float longPressTime;
    public UnityEngine.Events.UnityEvent onLongPress;
    public TextMeshProUGUI text,maskText;
    public GameObject maskObject;
    Animator animator;
    UnityEngine.UI.Button button;
    public bool IsMask {get;private set;}
    void Awake(){animator=GetComponent<Animator>();button=GetComponent<UnityEngine.UI.Button>();}
    // 18059d870 / 18059d980 hover changes the animator, not the mask.
    public void OnPointerEnter(PointerEventData e){if(animator)animator.SetBool("IsHighlighted",canHighlighting);}
    public void OnPointerExit(PointerEventData e){if(animator)animator.SetBool("IsHighlighted",false);}
    public void SetMask(bool value,string label=null){
        if(maskObject)maskObject.SetActive(value);
        if(!button)button=GetComponent<UnityEngine.UI.Button>();
        if(button)button.enabled=!value;
        if(label!=null&&maskText)maskText.text=label;
        IsMask=value;
    }
}
}


