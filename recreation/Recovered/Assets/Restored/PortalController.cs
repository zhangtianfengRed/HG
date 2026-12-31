using UnityEngine;
using ExposureUnnoticed2.Scripts.UI;
using ExposureUnnoticed2.Object3D.IngameManager;

namespace ExposureUnnoticed2.Object3D.Portal {
public sealed class PortalController : MonoBehaviour {
    [SerializeField] int stageType,id;
    [field:SerializeField] public Transform SpawnPoint {get; private set;}
    [SerializeField] GameObject effectObject,effectObjectNoEntry;
    [SerializeField] bool isHideInNight,isHideTrial;
    public int StageType=>stageType;
    public int Id=>id;
    public bool CanEntryByRank {get;private set;}
    void Start(){
        if(isHideTrial && TitleSceneView.IsTrial)gameObject.SetActive(false);
    }
    // 180640920. Feed actual player rank and world time when player initialization is available.
    public void OnChangeTime(int playerRank,bool daytime){
        CanEntryByRank=AssetReferencer.Catalog.MStage.Get(stageType).EnterRankLimit<=playerRank;
        bool visible=daytime||!isHideInNight;
        effectObject.SetActive(visible&&CanEntryByRank);
        effectObjectNoEntry.SetActive(visible&&!CanEntryByRank);
    }
}
}
