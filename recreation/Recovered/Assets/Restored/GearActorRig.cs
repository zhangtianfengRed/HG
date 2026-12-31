using System;
using UnityEngine;

// Serialized in import order, independent of the depth-first order of the hierarchy.
public sealed class GearActorRig : MonoBehaviour {
    public Transform[] joints;
    public int[] parents,siblings;
    public Renderer[] hair;
    public Transform hairRoot;
    // Disabled on the preview. GearLab steps these after the final playable sample.
    public DynamicBone[] chestDynamics;
    // A point fixed to the animated torso, independent of both simulated chains.
    public Transform chestFrame;
    public Vector3 chestPoint;
    public Quaternion chestBasis;

    public static GearActorRig Spawn(string key,Transform parent){
        var asset=Resources.Load<GameObject>("GearActors/"+key);
        if(!asset || asset.activeSelf || !asset.GetComponent<GearActorRig>())
            throw new InvalidOperationException("缺少角色预制体 "+key);
        return Instantiate(asset,parent,false).GetComponent<GearActorRig>();
    }
}
