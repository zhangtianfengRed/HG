using UnityEngine;
namespace ExposureUnnoticed2.Master.Rank {
public sealed class MRank : ScriptableObject {
    public MRankRecord[] records;
    public MRankRecord Get(int id) => System.Array.Find(records, row => row != null && row.Rank == id);
}
}
