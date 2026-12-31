using UnityEngine;
namespace ExposureUnnoticed2.Master.Item {
public sealed class MItemRecord : ScriptableObject {
    public int Type;
    [field: SerializeField] public string NameKey {get; private set;}
    public bool IsReusable;
    public bool IsValuables;
    public bool IsDelayConsume;
    public bool CanByOnlineShop;
    public bool CanDrop;
    [field: SerializeField] public string DescriptionKey {get; private set;}
    [field: SerializeField] public int Price {get; private set;}
}
}
