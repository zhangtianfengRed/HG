using UnityEngine;
namespace ExposureUnnoticed2.Master.Costume {
public sealed class RCostume : ScriptableObject {
    [field: SerializeField] public int Type {get; private set;}
    [field: SerializeField] public int Price {get; private set;}
    [field: SerializeField] public string DescriptionKey {get; private set;}
    [field: SerializeField] public bool IsNotHeelToe {get; private set;}
    [field: SerializeField] public float HeelToeShapeScale {get; private set;}
    [field: SerializeField] public string NameKey {get; private set;}
    [field: SerializeField] public int EquipMotionType {get; private set;}
    [field: SerializeField] public int CostumeCategory {get; private set;}
    [field: SerializeField] public int EffectType {get; private set;}
    [field: SerializeField] public int RpBonus {get; private set;}
    [field: SerializeField] public int StrangeBonus {get; private set;}
    [field: SerializeField] public int DokidokiBonus {get; private set;}
    [field: SerializeField] public float HeelSize {get; private set;}
    [field: SerializeField] public int BraChikubiType {get; private set;}
    public bool SlideManko;
    public bool SlideAnal;
}
}
