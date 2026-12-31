using UnityEngine;
namespace ExposureUnnoticed2.Master.Costume {
public sealed class MCostume : ScriptableObject {
    public RCostume[] records;
    public RCostume Get(int id) => System.Array.Find(records, row => row != null && row.Type == id);
}
}
