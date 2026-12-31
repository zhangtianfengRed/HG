using UnityEngine;
namespace ExposureUnnoticed2.Master.RankRelease {
public sealed class MRankRelease : ScriptableObject {
    public MRankReleaseRecord[] records;
    public MRankReleaseRecord Get(int id) => System.Array.Find(records, row => row != null && row.Type == id);
}
}
