using UnityEngine;
namespace ExposureUnnoticed2.Master.Clothes {
public sealed class MClothes : ScriptableObject {
    public MClothesRecord[] clothes;
    public MClothesRecord Get(int id) => System.Array.Find(clothes, row => row != null && row.ClothesType == id);
}
}
