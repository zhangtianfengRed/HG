using UnityEngine;
using UnityEngine.UI;
namespace ExposureUnnoticed2.ObjectUI.OptionMenu {
public class CustomizeCheckItemView:MonoBehaviour {
    public int customizeItemType;
    public TMPro.TextMeshProUGUI text;
    System.Action<bool> changed;
    Toggle toggle;
    public void Initialize(bool initial,System.Action<bool> callback){
        toggle=GetComponent<Toggle>();changed=callback;toggle.isOn=initial;
    }
    public void OnChangeToggle(int index){if(toggle)changed?.Invoke(toggle.isOn);}
}
}
