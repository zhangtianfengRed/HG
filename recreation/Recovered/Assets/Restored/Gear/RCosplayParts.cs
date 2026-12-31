using UnityEngine;
namespace ExposureUnnoticed2.Master.Cosplay {
public sealed class RCosplayParts : ScriptableObject {
    [field: SerializeField] public string NameKey {get; private set;}
    [field: SerializeField] public int Price {get; private set;}
    [field: SerializeField] public string DescriptionKey {get; private set;}
    [field: SerializeField] public bool IsNotSell {get; private set;}
    [field: SerializeField] public float HeelSize {get; private set;}
    [field: SerializeField] public bool IsStocking {get; private set;}
    [field: SerializeField] public bool IsEyeMaskEffect {get; private set;}
    [field: SerializeField] public bool IsCorset {get; private set;}
    [field: SerializeField] public bool IsFlattenTit {get; private set;}
    [field: SerializeField] public bool IsHideHair {get; private set;}
    [field: SerializeField] public bool IsHideInmou {get; private set;}
    [field: SerializeField] public bool IsHideFuta {get; private set;}
    [field: SerializeField] public bool IsNotHeelToe {get; private set;}
    [field: SerializeField] public float HeelToeShapeScale {get; private set;}
    [field: SerializeField] public int EquipMotionType {get; private set;}
    [field: SerializeField] public int CostumeCategory {get; private set;}
    [field: SerializeField] public int EffectType {get; private set;}
    [field: SerializeField] public int HiddenPartsType {get; private set;}
    [field: SerializeField] public float LookHiddenPartMaxStrange {get; private set;}
    [field: SerializeField] public int MinBreastSize {get; private set;}
    [field: SerializeField] public int[] ShrinkTypes {get; private set;}
    public bool SlideManko;
    public bool SlideAnal;
    [field: SerializeField] public int DokidokiBonus {get; private set;}
    [field: SerializeField] public int StrangeBonus {get; private set;}
    [field: SerializeField] public int RpBonus {get; private set;}
    [field: SerializeField] public int ReleaseRank {get; private set;}
    [field: SerializeField] public bool HideCensorPussy {get; private set;}
    [field: SerializeField] public bool HideCensorAnal {get; private set;}
    [field: SerializeField] public bool OffHipDynamicBone {get; private set;}
    [field: SerializeField] public bool IsHat {get; private set;}
    public float Discomfort;
    public int DiscomfortDirect;
    [field: SerializeField] public bool IsSteamHide {get; private set;}
    public bool IsShowCustomizeButton;
    public bool CanChangeColor;
    public string ChangeMaterialNumText;
    public int ChangeMaterialNum;
    public string ChangeBoolOption1Text;
    public string ChangeBoolOption2Text;
    public bool CanChangeInvisible;
    public int DefaultColorR;
    public int DefaultColorG;
    public int DefaultColorB;
    public int DefaultShadeColor;
    public int DefaultMaterialIndex;
    public bool DefaultChangeBoolOption1;
    public bool DefaultChangeBoolOption2;
    [field: SerializeField] public int Id {get; private set;}
    [field: SerializeField] public int ParentCosplayType {get; private set;}
}
}
