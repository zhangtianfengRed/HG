using UnityEngine;
namespace ExposureUnnoticed2.Master.Clothes {
[System.Serializable] public class ClothingAction {
    public string NameKey;
    public int Rp,State;
    public float FrontStrangeness,SideStrangeness,BackStrangeness;
    public bool IsArmActionFromPrev,IsArmActionFromNext;
}
public sealed class MClothesRecord : ScriptableObject {
    [field: SerializeField] public int Price {get; private set;}
    [field: SerializeField] public string DescriptionKey {get; private set;}
    [field: SerializeField] public string NameKey {get; private set;}
    public int ClothesType;
    public int ClothesStateAAfterPick;
    public ClothingAction[] Actions;
    public ClothingAction Get(int id) => System.Array.Find(Actions, row => row != null && row.State == id);
}
}
