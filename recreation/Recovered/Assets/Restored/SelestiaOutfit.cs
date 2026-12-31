using UnityEngine;
using System;
using System.Linq;

// Binds to the original avatar at runtime. Converted vertices are in Selestia_body local space.
public sealed class SelestiaOutfit : MonoBehaviour {
    public string label;
    public string packName, setName, partName;
    public int partType;
    public Mesh garmentMesh;
    [HideInInspector] public int[] coverage;
    [HideInInspector] public int fitRevision;
    public int[] Coverage(){
        if(coverage==null || coverage.Length==0)coverage=GarmentCoverage.Bake(garmentMesh?garmentMesh:GetComponent<SkinnedMeshRenderer>().sharedMesh);
        return coverage;
    }
    public int Wear(System.Collections.Generic.IEnumerable<SelestiaOutfit> wardrobe){
        int removed=0;
        foreach(var other in wardrobe)
            if(other && other!=this && other.gameObject.activeSelf && GarmentCoverage.Conflict(this,other)){
                other.gameObject.SetActive(false);removed++;
            }
        gameObject.SetActive(true);
        return removed;
    }
    public string[] bones;
    public int bodyVertexCount;
    public string[] morphs;
    SkinnedMeshRenderer body,cloth;
    int[] source;
    public static SkinnedMeshRenderer Body(Transform root) =>
        root.GetComponentsInChildren<SkinnedMeshRenderer>(true).First(x=>x.name=="Selestia_body" && x.sharedMesh);
    public void Bind(SkinnedMeshRenderer target) {
        if(target.sharedMesh.vertexCount!=bodyVertexCount || !target.bones.Select(b=>b?b.name:"").SequenceEqual(bones))
            throw new InvalidOperationException("Selestia skeleton does not match this garment");
        body=target;
        transform.SetParent(body.transform,false);
        cloth=GetComponent<SkinnedMeshRenderer>();
        var mesh=garmentMesh ? garmentMesh : cloth.sharedMesh;
        if(!mesh || mesh.bindposes.Length!=bones.Length)
            throw new InvalidOperationException("Garment bind poses do not match the skeleton");
        cloth.bones=body.bones;
        cloth.rootBone=body.rootBone;
        cloth.sharedMesh=mesh;
        cloth.localBounds=body.localBounds;
        cloth.updateWhenOffscreen=true;
        if(TryGetComponent<GearHairMotion>(out var motion))
            motion.Bind(body.GetComponentInParent<Animator>().GetBoneTransform(HumanBodyBones.Head));
        gameObject.layer=body.gameObject.layer;
        source=morphs.Select(n=>body.sharedMesh.GetBlendShapeIndex(n)).ToArray();
        LateUpdate();
    }
    void LateUpdate() {
        if(!body || !cloth) return;
        for(int i=0;i<source.Length;i++) if(source[i]>=0)
            cloth.SetBlendShapeWeight(i,body.GetBlendShapeWeight(source[i]));
    }
}




