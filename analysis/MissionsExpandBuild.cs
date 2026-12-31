using UnityEngine;
using UnityEditor;
using System;
using System.Linq;
using System.IO;
using System.Collections.Generic;
using Object=UnityEngine.Object;
public static class MissionsExpandBuild{
    [Serializable] class Root {public Part[] parts;public Mat[] materials;}
    [Serializable] class Part {public string name,group,kind,code,label,joint;public string[] mats;}
    [Serializable] class Mat {public string id,label,tex;public float[] color;}
    [Serializable] class Sub {public int[] t;}
    [Serializable] class Geo {public float[] p,uv;public Sub[] sub;}
    const string PathRoot="Assets/Resources/MissionsPlus/";
    static T Save<T>(T x,string p) where T:Object{
        var old=AssetDatabase.LoadAssetAtPath<T>(p);
        if(old){EditorUtility.CopySerialized(x,old);EditorUtility.SetDirty(old);return old;}
        AssetDatabase.CreateAsset(x,p);return x;
    }
    public static void Run(){
        var data=JsonUtility.FromJson<Root>(File.ReadAllText(PathRoot+"Wardrobe.json"));
        var body=SelestiaOutfit.Body(AssetDatabase.LoadAssetAtPath<GameObject>("Assets/SelekaTestRig.prefab").transform);
        string[] names=body.bones.Select(b=>b.name).ToArray();
        var bm=body.sharedMesh;
        var sf=new GarmentSurface(bm.vertices,bm.normals,bm.triangles,bm.boneWeights);
        foreach(var d in new[]{"Meshes","Items","Materials"})Directory.CreateDirectory(PathRoot+d);
        AssetDatabase.Refresh();
        var materials=new Dictionary<string,Material>();
        foreach(var row in data.materials){
            var mat=new Material(Shader.Find("Standard")){name=row.label};
            if(!string.IsNullOrEmpty(row.tex)){
                mat.mainTexture=AssetDatabase.LoadAssetAtPath<Texture2D>(PathRoot+"Textures/"+row.tex);
                if(!mat.mainTexture)throw new Exception(row.tex);
            }else mat.color=new Color(row.color[0],row.color[1],row.color[2],1);
            if(row.label=="Glass"){
                mat.SetFloat("_Mode",3);mat.SetFloat("_SrcBlend",1);mat.SetFloat("_DstBlend",10);
                mat.SetFloat("_ZWrite",0);mat.EnableKeyword("_ALPHAPREMULTIPLY_ON");mat.renderQueue=3000;
                mat.color=new Color(row.color[0],row.color[1],row.color[2],.22f);
            }
            mat.SetFloat("_Glossiness",.23f);
            materials.Add(row.id,Save(mat,PathRoot+"Materials/"+row.id.Replace(':','_')+".mat"));
        }
        int count=0;
        foreach(var part in data.parts){
            if(part.kind=="base")continue;
            var g=JsonUtility.FromJson<Geo>(File.ReadAllText("MissionsGeometry/"+part.name+".json"));
            var v=Enumerable.Range(0,g.p.Length/3).Select(i=>new Vector3(g.p[3*i],g.p[3*i+1],g.p[3*i+2])).ToArray();
            var mesh=new Mesh{name=part.name};
            if(v.Length>65535)mesh.indexFormat=UnityEngine.Rendering.IndexFormat.UInt32;
            var wide=part.group=="泳装浴衣"||part.group=="上装"||part.group=="下装";
            var skinned=part.kind=="wear";
            GarmentSurface.Hit[] hit=null;
            if(skinned && string.IsNullOrEmpty(part.joint)){
                var tr=g.sub.SelectMany(x=>x.t).ToArray();
                float gap=wide?.004f:part.group=="鞋袜"?.003f:.0022f;
                hit=sf.Fit(v,tr,gap,.037f);
            }
            mesh.vertices=v;
            mesh.uv=Enumerable.Range(0,v.Length).Select(i=>new Vector2(g.uv[i*2],g.uv[i*2+1])).ToArray();
            mesh.subMeshCount=g.sub.Length;
            for(int i=0;i<g.sub.Length;i++)mesh.SetTriangles(g.sub[i].t,i);
            if(skinned){
                mesh.bindposes=bm.bindposes;
                if(hit==null){
                    int id=Array.IndexOf(names,part.joint);
                    if(id<0)throw new Exception(part.joint);
                    mesh.boneWeights=Enumerable.Repeat(new BoneWeight{boneIndex0=id,weight0=1},v.Length).ToArray();
                }else{
                    mesh.boneWeights=hit.Select(sf.Skin).ToArray();
                    var d=new Vector3[bm.vertexCount];
                    for(int j=0;j<bm.blendShapeCount;j++){
                        var nf=bm.GetBlendShapeFrameCount(j);
                        if(nf==0)continue;
                        bm.GetBlendShapeFrameVertices(j,nf-1,d,null,null);
                        if(!hit.Any(p=>p.Sample(d).sqrMagnitude>1e-12f))continue;
                        for(int q=0;q<nf;q++){
                            bm.GetBlendShapeFrameVertices(j,q,d,null,null);
                            mesh.AddBlendShapeFrame(bm.GetBlendShapeName(j),bm.GetBlendShapeFrameWeight(j,q),hit.Select(p=>p.Sample(d)).ToArray(),null,null);
                        }
                    }
                }
            }
            mesh.RecalculateBounds();mesh.RecalculateNormals();mesh.RecalculateTangents();
            mesh=Save(mesh,PathRoot+"Meshes/"+part.name+".asset");
            var go=new GameObject(part.name);
            try{
                Renderer renderer;
                if(skinned){
                    renderer=go.AddComponent<SkinnedMeshRenderer>();
                    var item=go.AddComponent<SelestiaOutfit>();
                    item.label=part.name;item.partName=part.label;item.setName=part.group;item.packName="Secret Missions";
                    item.fitRevision=2;item.bones=names;item.bodyVertexCount=bm.vertexCount;item.garmentMesh=mesh;
                    item.morphs=Enumerable.Range(0,mesh.blendShapeCount).Select(mesh.GetBlendShapeName).ToArray();
                }else{
                    go.AddComponent<MeshFilter>().sharedMesh=mesh;
                    renderer=go.AddComponent<MeshRenderer>();
                }
                renderer.sharedMaterials=Enumerable.Range(0,g.sub.Length).Select(i=>materials[part.mats[Math.Min(i,part.mats.Length-1)]]).ToArray();
                if(!PrefabUtility.SaveAsPrefabAsset(go,PathRoot+"Items/"+part.name+".prefab"))throw new Exception(part.name);
            }finally{Object.DestroyImmediate(go);}
            count++;
            if(count%10==0)Debug.Log("SM staged "+count);
        }
        AssetDatabase.SaveAssets();
        Debug.Log("MissionsExpandBuild PASS count="+count+" materials="+materials.Count);
    }
}
