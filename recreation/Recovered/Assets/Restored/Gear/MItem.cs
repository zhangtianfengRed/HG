using UnityEngine;
namespace ExposureUnnoticed2.Master.Item {
public sealed class MItem : ScriptableObject {
    public MItemRecord[] records;
    public MItemRecord Get(int id) => System.Array.Find(records, row => row != null && row.Type == id);
}
}
