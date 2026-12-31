#if UNITY_EDITOR
using System;
using System.Collections.Generic;
using UnityEngine;

public static class GearHairBake {
    // Work in a Y-up head frame for both Z-up adapted meshes and native rigs.
    // Common coordinates keep adjacent pieces of a style in phase at seams.
    public static void Bake(Mesh mesh,Matrix4x4 headToMesh){
        var toHead=headToMesh.inverse;
        var vertices=mesh.vertices;
        var side=new Vector3[vertices.Length];
        var trail=new Vector3[vertices.Length];
        var twist=new Vector3[vertices.Length];
        bool movable=false;
        for(int i=0;i<vertices.Length;i++){
            var p=toHead.MultiplyPoint3x4(vertices[i]);
            float radius=Mathf.Sqrt(p.x*p.x+p.z*p.z);
            float free=Mathf.SmoothStep(0,1,Mathf.InverseLerp(.12f,-.04f,p.y));
            float tip=Mathf.SmoothStep(0,1,Mathf.InverseLerp(.04f,-.5f,p.y));
            float clearance=Mathf.SmoothStep(0,1,Mathf.InverseLerp(.06f,.18f,radius));
            float amount=free*(.009f+.048f*tip)*Mathf.Lerp(.22f,1,clearance);
            if(amount<.00001f)continue;
            movable=true;
            // Restrict radial movement near the face and shoulders. Long ends
            // swing farther, while the scalp and attachment points stay pinned.
            var radial=new Vector3(p.x,0,p.z)/Mathf.Max(radius,.001f);
            var inward=radial*(.94f-.56f*clearance);
            side[i]=headToMesh.MultiplyVector((Vector3.right-inward*radial.x)*amount);
            trail[i]=headToMesh.MultiplyVector((Vector3.forward-inward*radial.z)*amount);
            twist[i]=headToMesh.MultiplyVector(new Vector3(radial.z,0,-radial.x)*amount);
        }
        if(!movable)return;
        void Pair(string name,Vector3[] offsets){
            mesh.AddBlendShapeFrame(name+"+",100,offsets,null,null);
            for(int i=0;i<offsets.Length;i++)offsets[i]=-offsets[i];
            mesh.AddBlendShapeFrame(name+"-",100,offsets,null,null);
        }
        Pair("HairSway",side);
        Pair("HairTrail",trail);
        Pair("HairTwist",twist);
    }

    public static void Attach(GameObject asset,bool native){
        var pieces=new List<GearHairMotion.Panel>();
        float extent=0;
        foreach(var skin in asset.GetComponentsInChildren<SkinnedMeshRenderer>(true)){
            var mesh=skin.sharedMesh;
            int first=mesh.GetBlendShapeIndex("HairSway+");
            if(first<0)continue;
            if(mesh.GetBlendShapeIndex("HairTwist-")!=first+5)throw new InvalidOperationException(mesh.name);
            pieces.Add(new GearHairMotion.Panel{skin=skin,first=first});
            extent=Mathf.Max(extent,native?mesh.bounds.size.y:mesh.bounds.size.z);
        }
        if(pieces.Count==0)return;
        var motion=asset.AddComponent<GearHairMotion>();
        motion.panels=pieces.ToArray();
        motion.length=Mathf.InverseLerp(.22f,.72f,extent);
    }
}
#endif
