using TMPro;
using UnityEngine;

namespace ExposureUnnoticed2.ObjectUI.InGame.RingMenu {
public class ShortcutItemView : MonoBehaviour {
    public TextMeshProUGUI name;
    public TextMeshProUGUI buttonText;
    public Animator animator;
    public int chaseIndex;
    public int autoRunIndex;
    public int timeStopIndex;
    public int type;

    public void SetVisible(bool visible) { if(gameObject.activeSelf != visible) gameObject.SetActive(visible); }
    public void SetEmit(bool emit) { if(animator) animator.SetBool("IsEmit", emit); }
}
}
