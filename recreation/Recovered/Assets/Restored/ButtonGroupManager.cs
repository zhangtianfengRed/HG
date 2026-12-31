using UnityEngine;

namespace HadakaCoat.ObjectsUi.Common.Button {
// Native ButtonGroupManager: keeps one ButtonView highlighted/selected within a group.
public class ButtonGroupManager : MonoBehaviour {
    public int buttonGroupTintType;
    public ButtonView defaultSelected;
    public bool isOnlyUpperLayerButton;
    ButtonView current;

    void Start() { if(defaultSelected) Select(defaultSelected); }

    public void Select(ButtonView view) {
        if(current && current != view) current.SetMask(false);
        current = view;
        if(current) current.SetMask(true);
    }

    public ButtonView Current => current;
}
}
