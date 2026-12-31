using UnityEngine;

// The transform is the contact point on a particular seat or mattress, in prefab space.
public sealed class GearFurnitureSpot : MonoBehaviour {
    public string label;
    public bool bed;
    public float radius;
    public float floor;
    public float Distance(Vector3 feet){
        var delta=feet-transform.position;
        if(Mathf.Abs(feet.y-transform.parent.TransformPoint(0,floor,0).y)>.32f)return float.PositiveInfinity;
        delta.y=0;
        float distance=delta.magnitude;
        return distance<=radius?distance:float.PositiveInfinity;
    }
}
