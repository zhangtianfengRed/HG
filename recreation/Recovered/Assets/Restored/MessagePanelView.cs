using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace ExposureUnnoticed2.ObjectUI.InGame.MessagePanel {
// Native MessagePanelView: queues messages under itemParent (VerticalLayoutGroup), max MaxItemNum visible.
public class MessagePanelView : MonoBehaviour {
    public const int MaxItemNum = 5;
    public static MessagePanelView Instance {get; private set;}
    public GameObject dummyMessagePrefab;
    public GameObject messageItemPrefab;
    public GameObject logItemPrefab;
    public GameObject rankUpItemPrefab;
    public GameObject droneMissionCompleteItemPrefab;
    public VerticalLayoutGroup itemParent;
    readonly List<MessageItemView> itemList = new List<MessageItemView>();

    void Awake() { Instance = this; }
    void OnDestroy() { if(Instance == this) Instance = null; }

    public MessageItemView AddMessage(string text, float displayTime = MessageItemView.DisplayTime) {
        if(!messageItemPrefab) return null;
        Transform parent = itemParent ? itemParent.transform : transform;
        var go = Instantiate(messageItemPrefab, parent);
        go.SetActive(true);
        var view = go.GetComponent<MessageItemView>();
        if(!view) view = go.GetComponentInChildren<MessageItemView>(true);
        if(view) {
            view.Setup(text, displayTime);
            itemList.Add(view);
            view.onDestroy += () => itemList.Remove(view);
            while(itemList.Count > MaxItemNum) {
                var old = itemList[0];
                itemList.RemoveAt(0);
                if(old) Destroy(old.gameObject);
            }
        }
        return view;
    }

    public int ItemCount => itemList.Count;

    public void Show(string text) { AddMessage(text); }
    public void RankUp(string text) { AddMessage(text, MessageItemView.RankUpDisplayTime); }
}
}
