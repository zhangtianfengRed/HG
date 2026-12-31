using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor.AssetImporters;
using UnityEngine;
using Object=UnityEngine.Object;

// Depends on GearActorImporter and GearOutfitImporter. Only standalone hair
// renderers enter the local wardrobe, never the rest of a cast member.
[ScriptedImporter(1,"gearstyle",40)]
public sealed class GearStyleImporter : ScriptedImporter {
#pragma warning disable 0649
    [Serializable] class Recipe {
        public string player,style,cast;
        public string[] parts,missions;
        public Vector3 offset,scale;
    }
#pragma warning restore 0649

    static void Original(AssetImportContext ctx,Recipe recipe,GearHairStyle style){
        style.mount=GearHairStyle.Mount.Original;
        var player=GearImport.Load<GameObject>(ctx,recipe.player);
        var hair=player.GetComponentsInChildren<Transform>(true).Single(t=>t.name=="Hair");
        var source=hair.Find(recipe.style);
        if(!source)throw new InvalidDataException(recipe.style);
        var copy=Object.Instantiate(source.gameObject,style.transform,false);
        copy.name=source.name;
        copy.SetActive(true);
        foreach(var script in copy.GetComponentsInChildren<MonoBehaviour>(true))
            if(script && !(script is DynamicBone))Object.DestroyImmediate(script);
        var links=new List<GearHairStyle.Collision>();
        foreach(var chain in copy.GetComponentsInChildren<DynamicBone>(true)){
            if(chain.m_Colliders==null)continue;
            foreach(var collider in chain.m_Colliders){
                if(!collider || !Enum.TryParse(collider.name,out HumanBodyBones bone))
                    throw new InvalidDataException("发型碰撞体无法映射 "+recipe.style);
                links.Add(new GearHairStyle.Collision{chain=chain,bone=bone});
            }
            // Keep the order, but never serialize a reference back to Player.
            chain.m_Colliders.Clear();
        }
        style.collisions=links.ToArray();
        var skins=copy.GetComponentsInChildren<SkinnedMeshRenderer>(true);
        style.skins=recipe.parts.Select(id=>skins.Single(s=>s.name==id)).ToArray();
        if(skins.Length!=style.skins.Length)throw new InvalidDataException("本体发型分件已变化");
        foreach(var t in copy.GetComponentsInChildren<Transform>(true))t.gameObject.layer=30;
    }

    static SkinnedMeshRenderer Piece(Transform root,string id,Mesh mesh,Material[] materials){
        var child=new GameObject(id){layer=30};
        child.transform.SetParent(root,false);
        var skin=child.AddComponent<SkinnedMeshRenderer>();
        skin.sharedMesh=mesh;
        skin.sharedMaterials=materials;
        skin.updateWhenOffscreen=true;
        return skin;
    }

    static void Missions(AssetImportContext ctx,Recipe recipe,GearHairStyle style){
        style.mount=GearHairStyle.Mount.Body;
        style.skins=new SkinnedMeshRenderer[recipe.parts.Length];
        for(int i=0;i<style.skins.Length;i++){
            var asset=GearImport.Load<GameObject>(ctx,recipe.missions[i]);
            var source=asset.GetComponent<SkinnedMeshRenderer>();
            var item=asset.GetComponent<SelestiaOutfit>();
            if(asset.name!=recipe.parts[i] || item.morphs?.Length>0)
                throw new InvalidDataException("任务发型分件已变化 "+asset.name);
            style.skins[i]=Piece(style.transform,asset.name,source.sharedMesh,source.sharedMaterials);
        }
        GearHairBake.Attach(style.gameObject,false);
    }

    static void Cast(AssetImportContext ctx,Recipe recipe,GearHairStyle style){
        style.mount=GearHairStyle.Mount.Head;
        var donor=GearImport.Load<GameObject>(ctx,recipe.cast);
        var frame=new GameObject("Fit"){layer=30}.transform;
        frame.SetParent(style.transform,false);
        frame.localPosition=recipe.offset;
        frame.localScale=recipe.scale;
        style.skins=new SkinnedMeshRenderer[recipe.parts.Length];
        for(int i=0;i<style.skins.Length;i++){
            var id=recipe.parts[i];
            var src=donor.transform.Find(id).GetComponent<SkinnedMeshRenderer>();
            // Native vertices already share actor bind space. Only the local
            // copy gets a rigid head binding. Keep the authored motion channels.
            var mesh=Object.Instantiate(src.sharedMesh);
            mesh.name=id;
            var weights=new BoneWeight[mesh.vertexCount];
            for(int j=0;j<weights.Length;j++)weights[j].weight0=1;
            mesh.bindposes=new[]{Matrix4x4.identity};
            mesh.boneWeights=weights;
            ctx.AddObjectToAsset("part_"+id,mesh);
            var skin=Piece(frame,id,mesh,src.sharedMaterials);
            skin.bones=new[]{frame};
            skin.rootBone=frame;
            var bounds=mesh.bounds;
            bounds.Expand(.2f);
            skin.localBounds=bounds;
            style.skins[i]=skin;
        }
        GearHairBake.Attach(style.gameObject,true);
    }

    public override void OnImportAsset(AssetImportContext ctx){
        var recipe=JsonUtility.FromJson<Recipe>(File.ReadAllText(ctx.assetPath));
        var root=new GameObject(Path.GetFileNameWithoutExtension(ctx.assetPath)){layer=30};
        root.SetActive(false);
        try{
            var style=root.AddComponent<GearHairStyle>();
            if(!string.IsNullOrEmpty(recipe.player))Original(ctx,recipe,style);
            else if(!string.IsNullOrEmpty(recipe.cast))Cast(ctx,recipe,style);
            else Missions(ctx,recipe,style);
            foreach(var skin in style.skins)
                if(!skin.sharedMesh || skin.sharedMaterials.Any(m=>!m))
                    throw new InvalidDataException("缺少发型网格或材质 "+skin.name);
            ctx.AddObjectToAsset("style",root);
            ctx.SetMainObject(root);
        }catch{Object.DestroyImmediate(root);throw;}
    }
}
