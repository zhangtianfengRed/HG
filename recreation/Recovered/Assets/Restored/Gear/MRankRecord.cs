using UnityEngine;
namespace ExposureUnnoticed2.Master.Rank {
public sealed class MRankRecord : ScriptableObject {
    public int Rank;
    public string NameKey;
    public int NeedRp;
    public float DokidokiBoostScale;
    public int NeedFearUpRp;
    public int FearLevelBias;
    public int LostRpByGameOver;
}
}
