using System.Collections.Generic;
using UnityEngine;

namespace ExposureUnnoticed2.ObjectUI.InGame.Compass {
// Native CompassView: horizontal compass strip (w/n/e/s markers) that slides with player yaw and projects target icons.
public class CompassView : MonoBehaviour {
    public static CompassView Instance {get; private set;}
    public float a = 2.3f;
    public Transform w, n, e, s;
    public Transform[] childs;
    public Transform targetIconParent;
    public GameObject targetIcon;
    public GameObject homeIconObject;
    public Transform portalChildList;
    public Transform targetList;
    readonly List<GameObject> targetIcons = new List<GameObject>();

    void Awake() { Instance = this; }
    void OnDestroy() { if(Instance == this) Instance = null; }

    public void SetHomeVisible(bool visible) { if(homeIconObject) homeIconObject.SetActive(visible); }

    public void AddTarget(Transform target, int iconType = 0) {
        if(!targetIcon || !targetIconParent) return;
        var go = Instantiate(targetIcon, targetIconParent);
        go.SetActive(true);
        var icon = go.GetComponent<CompassIconView>();
        if(icon) icon.SetType(iconType);
        targetIcons.Add(go);
    }

    void LateUpdate() {
        var pc = ExposureUnnoticed2.Object3D.Player.Scripts.PlayerController.Instance;
        if(!pc) return;
        float yaw = pc.Locomotion ? pc.Locomotion.Yaw : pc.transform.eulerAngles.y;
        // Cardinal markers slide along local X by relative bearing.
        Place(w, 270f, yaw);
        Place(n, 0f, yaw);
        Place(e, 90f, yaw);
        Place(s, 180f, yaw);
        if(homeIconObject) {
            float bearing = pc.transform.eulerAngles.y;
            var rt = homeIconObject.transform as RectTransform;
            if(rt) rt.anchoredPosition = new Vector2(Mathf.DeltaAngle(yaw, bearing) * a, rt.anchoredPosition.y);
        }
    }

    void Place(Transform marker, float worldBearing, float yaw) {
        if(!marker) return;
        float delta = Mathf.DeltaAngle(yaw, worldBearing);
        var rt = marker as RectTransform;
        if(rt) rt.anchoredPosition = new Vector2(Mathf.Clamp(delta * a, -160f, 160f), rt.anchoredPosition.y);
    }
}
}
