using UnityEngine;
namespace ExposureUnnoticed2.Master.Cosplay {
public sealed class MCosplay : ScriptableObject {
    public RCosplay[] records;
    public RCosplay Get(int id) => System.Array.Find(records, row => row != null && row.Type == id);
}
}
