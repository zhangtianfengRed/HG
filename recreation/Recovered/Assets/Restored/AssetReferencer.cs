using UnityEngine;
namespace ExposureUnnoticed2.Object3D.IngameManager {
public class AssetReferencer:MonoBehaviour {
    public ExposureUnnoticed2.Master.Stage.MStage MStage;
    public ExposureUnnoticed2.Master.Item.MItem MItem;
    public ExposureUnnoticed2.Master.Clothes.MClothes MClothes;
    public ExposureUnnoticed2.Master.Costume.MCostume MCostume;
    public ExposureUnnoticed2.Master.Cosplay.MCosplay MCosplay;
    public ExposureUnnoticed2.Master.Rank.MRank MRank;
    public ExposureUnnoticed2.Master.RankRelease.MRankRelease MRankRelease;
    public MonoBehaviour ChooseLanguagePanel,SelectDifficultyPanel,SelectSexOptionPanel,ManualSavePanel;
    public TMPro.TMP_FontAsset fontKr,fontSc,fontTc,fontGL,fontTh,defaultFont;
    public Material[] fontMaterials;
    // Wired in Resources/SystemManager.prefab to the recovered models bundle (Player.prefab / SimpleManustia.prefab).
    public GameObject Player,UiPlayer,DroppedCoat;
    public Material SweatBody,Inmon,Rakugaki,ClothesPaint,TattooDark,TattooFlower1,TattooFlower2,TattooLotus,TattooSatanism,TattooSlave,RubberSuit,FutanariPaint,FutanariMaterial,FutanariRubberMaterial;
    public Texture RubberSuitBlack,RubberSuitWhite;
    static AssetReferencer catalog;
    public static AssetReferencer Catalog {
        get {
            if(!catalog)catalog=Resources.Load<GameObject>("SystemManager").GetComponentInChildren<AssetReferencer>(true);
            return catalog;
        }
    }
    public static T Open<T>(MonoBehaviour panel,Transform parent) where T:MonoBehaviour {
        if(!panel)throw new MissingReferenceException(typeof(T).Name);
        return Instantiate(panel.gameObject,parent,false).GetComponent<T>();
    }
}
}


