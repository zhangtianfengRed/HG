using System;
using System.IO;
using UnityEngine;

// Imported style root. All meshes, renderer groups and dynamic chains are
// serialized in the asset. Only references to the current preview are bound here.
public sealed class GearHairStyle : MonoBehaviour {
    public enum Mount { Original, Body, Head }
    public Mount mount;
    public SkinnedMeshRenderer[] skins;
    [Serializable] public struct Collision {
        public DynamicBone chain;
        public HumanBodyBones bone;
    }
    public Collision[] collisions;

    public void Bind(Animator actor,SkinnedMeshRenderer body,Transform head){
        if(mount==Mount.Body){
            var bones=body.bones;
            foreach(var skin in skins){
                if(skin.sharedMesh.bindposeCount!=bones.Length)throw new InvalidDataException("任务发型绑定不匹配");
                skin.bones=bones;
                skin.rootBone=body.rootBone;
                skin.localBounds=body.localBounds;
            }
        }
        if(collisions!=null)foreach(var entry in collisions){
            var joint=actor.GetBoneTransform(entry.bone);
            if(!joint || !joint.TryGetComponent<DynamicBoneCollider>(out var collider))
                throw new InvalidDataException("发型碰撞体缺失 "+entry.bone);
            if(entry.chain.m_Colliders==null)
                entry.chain.m_Colliders=new System.Collections.Generic.List<DynamicBoneColliderBase>();
            entry.chain.m_Colliders.Add(collider);
        }
        if(TryGetComponent<GearHairMotion>(out var motion))motion.Bind(head);
    }
}
