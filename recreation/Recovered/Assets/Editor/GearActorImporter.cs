using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using UnityEditor;
using UnityEditor.AssetImporters;
using UnityEngine;

[ScriptedImporter(5,"gearactor",30)]
public sealed class GearActorImporter : ScriptedImporter {
#pragma warning disable 0649
    [Serializable] class Recipe { public string player,rig,legacy,groom,group; public int headIndex,style; public bool figure; }
    [Serializable] class Rig { public Joint[] joints; }
    [Serializable] class Joint { public string name; public int parent; public float[] pos,rot,scale; }
#pragma warning restore 0649
    static Transform Child(Transform parent,string name){
        var t=new GameObject(name){layer=30}.transform;
        t.SetParent(parent,false);
        return t;
    }
    static Vector3 V(float[] v)=>new Vector3(v[0],v[1],v[2]);
    static void Native(GearActorRig rig,string file){
        var rows=JsonUtility.FromJson<Rig>(File.ReadAllText(file)).joints;
        rig.joints=new Transform[rows.Length];
        for(int i=0;i<rows.Length;i++){
            var j=rows[i];
            var t=Child(j.parent<0?rig.transform:rig.joints[j.parent],j.name);
            t.localPosition=V(j.pos);
            t.localRotation=new Quaternion(j.rot[0],j.rot[1],j.rot[2],j.rot[3]);
            t.localScale=V(j.scale);
            rig.joints[i]=t;
        }
    }

    // Only the model, skin bindings and the selected secondary motion belong in
    // the preview. Importing the entire player would also run its gameplay scripts.
    static void Player(GearActorRig rig,GameObject player){
        var actor=player.GetComponentsInChildren<Animator>(true).Single(a=>a.avatar && a.avatar.isHuman);
        var root=actor.transform;
        var body=SelestiaOutfit.Body(root);
        var hair=root.GetComponentsInChildren<Transform>(true).Single(t=>t.name=="Hair");
        var links=new Dictionary<Transform,int>{{root,0}};
        var nodes=new List<Transform>{rig.transform};
        var parents=new List<int>{-1};
        var siblings=new List<int>{-1};
        Transform Copy(Transform src){
            if(!src)return null;
            if(links.TryGetValue(src,out int index))return nodes[index];
            if(!src.IsChildOf(root))throw new InvalidDataException("外部骨骼 "+src.name);
            var dst=Child(Copy(src.parent),src.name);
            dst.localPosition=src.localPosition;
            dst.localRotation=src.localRotation;
            dst.localScale=src.localScale;
            links.Add(src,nodes.Count);
            nodes.Add(dst);
            parents.Add(links[src.parent]);
            siblings.Add(src.GetSiblingIndex());
            return dst;
        }
        bool Selected(Transform t){
            for(;t!=root;t=t.parent)if(!t.gameObject.activeSelf)return false;
            return true;
        }
        var human=new HashSet<string>((actor.avatar.humanDescription.human??Array.Empty<HumanBone>()).Select(b=>b.boneName));
        foreach(var t in root.GetComponentsInChildren<Transform>(true))
            if(human.Contains(t.name) && Selected(t))Copy(t);
        foreach(var src in root.GetComponentsInChildren<Renderer>(true)){
            if(src!=body && (!src.enabled || !Selected(src.transform)))continue;
            Renderer renderer;
            if(src is SkinnedMeshRenderer skin && skin.sharedMesh){
                var dst=Copy(src.transform).gameObject.AddComponent<SkinnedMeshRenderer>();
                dst.sharedMesh=skin.sharedMesh;
                dst.bones=skin.bones.Select(Copy).ToArray();
                dst.rootBone=Copy(skin.rootBone);
                dst.localBounds=skin.localBounds;
                dst.updateWhenOffscreen=true;
                renderer=dst;
            }else if(src is MeshRenderer && src.TryGetComponent<MeshFilter>(out var filter) && filter.sharedMesh){
                var go=Copy(src.transform).gameObject;
                go.AddComponent<MeshFilter>().sharedMesh=filter.sharedMesh;
                renderer=go.AddComponent<MeshRenderer>();
            }else continue;
            renderer.sharedMaterials=src.sharedMaterials;
        }
        rig.hairRoot=Copy(hair);
        rig.hair=rig.hairRoot.GetComponentsInChildren<Renderer>(true);
        // Some selectable hair chains use the player's torso colliders. Copy
        // their settings onto the isolated rig so no scene references escape.
        foreach(var collider in root.GetComponentsInChildren<DynamicBoneCollider>(true)){
            if(collider.name=="Spine" || collider.name=="Hips" || collider.name=="Chest")
                EditorUtility.CopySerialized(collider,Copy(collider.transform).gameObject.AddComponent<DynamicBoneCollider>());
        }
        foreach(var src in hair.GetComponentsInChildren<DynamicBone>(true)){
            if(!src.enabled || !Selected(src.transform))continue;
            var style=src.transform;
            while(style!=hair && style.parent!=hair)style=style.parent;
            if(!rig.hair.Any(r=>r.transform.IsChildOf(style)))continue;
            if(src.m_Colliders?.Count>0 || src.m_ReferenceObject)
                throw new InvalidDataException("发型动态依赖已变化 "+src.name);
            var dst=Copy(src.transform).gameObject.AddComponent<DynamicBone>();
            EditorUtility.CopySerialized(src,dst);
            dst.m_Root=Copy(src.m_Root);
            dst.m_Roots=src.m_Roots?.Select(Copy).ToList();
            dst.m_Exclusions=src.m_Exclusions?.Select(Copy).ToList();
            foreach(var t in src.GetComponentsInChildren<Transform>(true))Copy(t);
        }
        // Bind by the body's actual palette. Costume copies have identical bone names.
        // Keep the existing hierarchy and exclude every non-body child of these chains.
        var palette=body.bones;
        var chest=palette[59].parent.parent;
        if(!chest || chest!=palette[62].parent.parent || chest.name!="Chest")
            throw new InvalidDataException("胸廓参考关节与身体蒙皮不一致");
        rig.chestFrame=nodes[links[chest]];
        rig.chestPoint=chest.InverseTransformPoint((palette[60].position+palette[63].position)*.5f);
        rig.chestBasis=Quaternion.Inverse(chest.rotation)*root.rotation;
        var solvers=player.GetComponentsInChildren<DynamicBone>(true);
        rig.chestDynamics=new DynamicBone[2];
        for(int side=0;side<2;side++){
            int first=side==0?59:62;
            var src=solvers.Single(d=>d.enabled && d.m_Root==palette[first]);
            if(src.m_ReferenceObject || src.m_Colliders?.Count>0 || src.m_Roots?.Count>0)
                throw new InvalidDataException("胸部物理依赖已变化 "+src.name);
            var chain=new Transform[3];
            for(int k=0;k<chain.Length;k++)chain[k]=nodes[links[palette[first+k]]];
            if(chain[1].parent!=chain[0] || chain[2].parent!=chain[1])
                throw new InvalidDataException("胸部绑定已变化 "+chain[0].name);
            // A distinct existing parent per side gives the serialized components
            // unique import identifiers without adding anything to the hierarchy.
            var dst=chain[0].parent.gameObject.AddComponent<DynamicBone>();
            EditorUtility.CopySerialized(src,dst);
            dst.enabled=false;
            dst.m_Root=chain[0];
            dst.m_Exclusions=new List<Transform>();
            foreach(var joint in chain)
                foreach(Transform child in joint)
                    if(!chain.Contains(child))dst.m_Exclusions.Add(child);
            rig.chestDynamics[side]=dst;
        }
        rig.joints=nodes.ToArray();
        rig.parents=parents.ToArray();
        rig.siblings=siblings.ToArray();
        var animator=rig.gameObject.AddComponent<Animator>();
        animator.avatar=actor.avatar;
        animator.applyRootMotion=false;
        animator.cullingMode=AnimatorCullingMode.AlwaysAnimate;
    }
    static void Legacy(AssetImportContext ctx,Recipe recipe){
        var template=GearImport.Load<GameObject>(ctx,recipe.legacy);
        var asset=UnityEngine.Object.Instantiate(template);
        asset.name=template.name;
        asset.SetActive(false);
        try{
            var item=asset.GetComponent<SelestiaOutfit>();
            var skin=asset.GetComponent<SkinnedMeshRenderer>();
            var mesh=UnityEngine.Object.Instantiate(item.garmentMesh?item.garmentMesh:skin.sharedMesh);
            mesh.name=template.name;
            GearHairBake.Bake(mesh,mesh.bindposes[recipe.headIndex].inverse);
            ctx.AddObjectToAsset("mesh",mesh);
            item.garmentMesh=skin.sharedMesh=mesh;
            GearHairBake.Attach(asset,false);
            // These two styles are split across independent source prefabs.
            // Their pieces must have the same spring time constant.
            if(asset.TryGetComponent<GearHairMotion>(out var motion)){
                if(recipe.group=="Apple Hair")motion.length=1;
                if(recipe.group=="Bob Hair")motion.length=0;
            }
            ctx.AddObjectToAsset("hair",asset);
            ctx.SetMainObject(asset);
        }catch{UnityEngine.Object.DestroyImmediate(asset);throw;}
    }
    static Mesh Body(AssetImportContext ctx)=>GearImport.Load<Mesh>(ctx,"Assets/Resources/HypnoPreviewBody.asset");
    static void Groom(AssetImportContext ctx,Recipe recipe){
        ctx.DependsOnSourceAsset(recipe.groom);
        using(var reader=new BinaryReader(File.OpenRead(recipe.groom))){
            if(reader.ReadUInt32()!=0x31475748)throw new InvalidDataException(recipe.groom);
            int n=reader.ReadInt32(),count=reader.ReadInt32(),styles=reader.ReadInt32();
            if(n!=44800 || count!=166608 || styles!=9 || recipe.style<0 || recipe.style>=styles ||
               reader.BaseStream.Length!=28L+4L*count+56L*n*styles)throw new InvalidDataException(recipe.groom);
            var color=new Color(reader.ReadSingle(),reader.ReadSingle(),reader.ReadSingle());
            var triangles=new int[count];
            for(int i=0;i<count;i++)triangles[i]=reader.ReadInt32();
            reader.BaseStream.Position+=56L*n*recipe.style;
            Vector3[] Points(){
                var v=new Vector3[n];
                for(int i=0;i<n;i++)v[i]=new Vector3(reader.ReadSingle(),reader.ReadSingle(),reader.ReadSingle());
                return v;
            }
            var rest=Points();var thin=Points();var thick=Points();
            var indices=reader.ReadBytes(4*n);var weights=new BoneWeight[n];
            for(int i=0;i<n;i++){
                thin[i]-=rest[i];thick[i]-=rest[i];
                weights[i]=new BoneWeight{
                    boneIndex0=indices[4*i],boneIndex1=indices[4*i+1],boneIndex2=indices[4*i+2],boneIndex3=indices[4*i+3],
                    weight0=reader.ReadSingle(),weight1=reader.ReadSingle(),weight2=reader.ReadSingle(),weight3=reader.ReadSingle()};
            }
            var mesh=new Mesh{name="Groom "+recipe.style,vertices=rest,triangles=triangles,
                uv=rest.Select(p=>new Vector2(p.x,p.z)).ToArray(),bindposes=Body(ctx).bindposes,boneWeights=weights};
            mesh.RecalculateNormals();mesh.RecalculateTangents();mesh.RecalculateBounds();
            mesh.AddBlendShapeFrame("Thin",100,thin,null,null);
            mesh.AddBlendShapeFrame("Thick",100,thick,null,null);
            SourceWardrobe.BakeFigure(mesh);
            var material=new Material(GearImport.Load<Material>(ctx,"Assets/Resources/ManakaToon/lilToon.mat").shader){color=color};
            var asset=new GameObject(mesh.name){layer=30};
            asset.SetActive(false);
            var skin=asset.AddComponent<SkinnedMeshRenderer>();
            skin.sharedMesh=mesh;skin.sharedMaterial=material;skin.updateWhenOffscreen=true;
            ctx.AddObjectToAsset("mesh",mesh);
            ctx.AddObjectToAsset("material",material);
            ctx.AddObjectToAsset("groom",asset);
            ctx.SetMainObject(asset);
        }
    }
    public override void OnImportAsset(AssetImportContext ctx){
        var recipe=JsonUtility.FromJson<Recipe>(File.ReadAllText(ctx.assetPath));
        if(!string.IsNullOrEmpty(recipe.legacy)){Legacy(ctx,recipe);return;}
        if(!string.IsNullOrEmpty(recipe.groom)){Groom(ctx,recipe);return;}
        if(recipe.figure){
            var mesh=UnityEngine.Object.Instantiate(Body(ctx));
            mesh.name="Manaka Figure";
            SourceWardrobe.BakeFigure(mesh,SelestiaOutfit.Body(GearImport.Load<GameObject>(ctx,recipe.player).transform));
            ctx.AddObjectToAsset("body",mesh);
            ctx.SetMainObject(mesh);
            return;
        }
        var asset=new GameObject(Path.GetFileNameWithoutExtension(ctx.assetPath)){layer=30};
        asset.SetActive(false);
        try{
            var rig=asset.AddComponent<GearActorRig>();
            if(!string.IsNullOrEmpty(recipe.player))Player(rig,GearImport.Load<GameObject>(ctx,recipe.player));
            else{
                ctx.DependsOnSourceAsset(recipe.rig);
                Native(rig,recipe.rig);
            }
            ctx.AddObjectToAsset("actor",asset);
            ctx.SetMainObject(asset);
        }catch{UnityEngine.Object.DestroyImmediate(asset);throw;}
    }
}
