using UnityEngine;
namespace ExposureUnnoticed2.Master.Stage {
public class MStageRecord:ScriptableObject {
    public int StageType;
    public string SceneName,StageNameKey;
    public bool IsGoalTarget;
    public int NpcNum,NpcNumNight;
    public bool NpcNumRandom,NpcNumRandomInitExist;
    public int FearLevelPenalty,StageRpBonus100,DefaultLightBareyasusaScale100;
    public float StartSightScaleReduceDist;
    public bool IsProhibitedWaitArea;
    public int EnterRankLimit;
    public bool IsUseDrone;
    public float DroneMissionRpBonus;
    public bool IsNoRandomStartDroneMission,IsNightSpermDecal;
    public int NpcTalkNumDaytime,NpcTalkNumNight,NpcFixSitNumDaytime,NpcFixSitNumNight;
}
}
