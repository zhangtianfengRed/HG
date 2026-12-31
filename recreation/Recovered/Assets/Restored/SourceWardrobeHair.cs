using System;
using System.IO;
using UnityEngine;
using Object=UnityEngine.Object;

public sealed partial class SourceWardrobe {
    // Hair-only sources participate in the same item, set override and release
    // paths as clothes, but don't own a mannequin, motion library or figure.
    string hairFolder;
    static SourceWardrobe HairSource(string label,string folder)=>
        new SourceWardrobe(label,true){hairFolder=folder};

    void OpenHair(MissionsPreview preview){
        stage=preview;
        var data=Resources.Load<TextAsset>("GearStyles/"+hairFolder+"/catalog");
        if(!data)throw new InvalidDataException("缺少发型目录 "+source);
        catalog=JsonUtility.FromJson<Catalog>(data.text);
        catalog.animations=Array.Empty<Clip>();
        detail="";
    }

    Outfit BuildHair(Item item){
        string path="GearStyles/"+hairFolder+"/"+item.key;
        var asset=Resources.Load<GameObject>(path);
        if(!asset || asset.activeSelf || !asset.TryGetComponent<GearHairStyle>(out var style) ||
           item.slot!="Hair" || style.skins.Length!=item.parts.Length || item.parts.Length==0)
            throw new InvalidDataException("发型预制体与目录不一致 "+path);
        var head=stage.Model.GetBoneTransform(HumanBodyBones.Head);
        var target=local.Figure.body;
        var parent=style.mount==GearHairStyle.Mount.Body?target.transform:
                   style.mount==GearHairStyle.Mount.Original?stage.Model.GetComponent<GearActorRig>().hairRoot:head;
        if(!head || !parent)throw new InvalidDataException("缺少预览发型挂点");
        var obj=new Outfit{item=item,color=0,root=Object.Instantiate(asset,parent,false)};
        try{
            var instance=obj.root.GetComponent<GearHairStyle>();
            instance.Bind(stage.Model,target,head);
            for(int i=0;i<item.parts.Length;i++){
                var skin=instance.skins[i];
                if(!skin || !skin.sharedMesh || skin.name!=item.parts[i])
                    throw new InvalidDataException("发型子件不匹配 "+path+"/"+item.parts[i]);
                obj.nodes.Add(item.parts[i],skin);
                GearLabLook.SetSurface(skin,skin.sharedMaterials,"Hair",instance.mount==GearHairStyle.Mount.Original);
            }
            return obj;
        }catch{obj.Release();throw;}
    }
}
