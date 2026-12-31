using UnityEngine;
namespace ExposureUnnoticed2.Master.Stage {
public class MStage:ScriptableObject {
    public MStageRecord[] stages;
    public MStageRecord Get(int type){
        foreach(var row in stages)if(row&&row.StageType==type)return row;
        throw new System.InvalidOperationException("No stage "+type);
    }
}
}
