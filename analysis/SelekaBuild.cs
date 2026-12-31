using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using UnityEngine;
using UnityEditor;
using Object=UnityEngine.Object;
public static class SelekaBuild {
    [Serializable] class Data { public Item[] items,props; public Mat[] materials; public string[] clips; }
    [Serializable] class Item { public string name,mesh,group; public int slot,bones; public string[] materials; public int[] keep; }
    [Serializable] class Mat {public string id,name,tex;public float[] color;}
    const string Root="Assets/Resources/SelekaPack/",Src="Assets/SelekaSource/";
    static Mesh body;
    static string[] names;
    static GarmentSurface surface;
    static Dictionary<string,Material> mats=new Dictionary<string,Material>();
    static Dictionary<string,Mesh> fitted=new Dictionary<string,Mesh>();
    static Mesh Convert(Item item){
        if(fitted.TryGetValue(item.name,out var cached))return cached;
        var raw=AssetDatabase.LoadAssetAtPath<Mesh>(Src+item.mesh);
        var poses=raw.bindposes;
        if(poses.Length!=item.bones)throw new Exception(item.name+" skeleton mismatch");
        Vector3 Pivot(int i)=>poses[i].inverse.MultiplyPoint3x4(Vector3.zero);
        int head=item.bones==38?7:4;
        var hip=Pivot(0);var span=Pivot(head)-hip;
        var up=span.normalized;
        var right=Vector3.ProjectOnPlane(hip-Pivot(head+2),up).normalized;
        var back=Vector3.Cross(up,right);
        var inv=4.64f/span.magnitude;
        if(!float.IsFinite(inv)||back.sqrMagnitude<.95f)throw new Exception("invalid frame "+item.name);
        var idx=new Dictionary<int,int>();var ids=new List<int>();
        int Remap(int i){if(idx.TryGetValue(i,out int r))return r;idx[i]=ids.Count;ids.Add(i);return ids.Count-1;}
        var sub=item.keep.Select(k=>raw.GetTriangles(k).Select(Remap).ToArray()).ToArray();
        var v=raw.vertices;var uv=raw.uv;
        var pos=new Vector3[ids.Count];
        bool accessory=item.slot==6||item.slot==7;
        float[] from={0,.8f,4.99f,9.01f,10.1f,10.86f,12.47f,12.7f,13.4f};
        float[] to={0,.09f,.41f,.713f,.83f,.914f,1.049f,1.07f,1.125f};
        for(int i=0;i<ids.Count;i++){
            var d=(v[ids[i]]-hip)*inv;
            float x=Vector3.Dot(right,d),y=Vector3.Dot(back,d)-.04f,z=Vector3.Dot(up,d)+8.76f;
            int k=0;while(k<from.Length-2&&z>from[k+1])k++;
            float h=Mathf.LerpUnclamped(to[k],to[k+1],(z-from[k])/(from[k+1]-from[k]));
            float side=x*.086f;
            float depth=y*.086f;
            if(accessory){
                h=1.125f+(z-13.4f)*.082f;side=x*.082f;depth=(y+.04f)*.082f-.004f;
            } else {
                float blend=Mathf.Clamp01((z-9.8f)/1.5f)*Mathf.Clamp01((1.9f-Mathf.Abs(x))/.85f);
                depth-=blend*.017f;
                if(z<8.9f)side+=Mathf.Sign(x)*Mathf.Clamp01(Mathf.Abs(x)/.65f)*Mathf.Clamp01((8.9f-z)/4)*.014f;
            }
            pos[i]=new Vector3(side,depth,h);
        }
        if(pos.Any(p=>!(p.sqrMagnitude<4)))throw new Exception("outlier "+item.name);
        var mesh=new Mesh{name=item.name};
        mesh.indexFormat=UnityEngine.Rendering.IndexFormat.UInt32;
        var targets=accessory?null:surface.Fit(pos,sub.SelectMany(x=>x).ToArray(),.0035f,.034f);
        mesh.vertices=pos;mesh.uv=ids.Select(i=>uv[i]).ToArray();
        mesh.subMeshCount=sub.Length;
        for(int i=0;i<sub.Length;i++)mesh.SetTriangles(sub[i],i);
        mesh.bindposes=body.bindposes;
        if(accessory)mesh.boneWeights=Enumerable.Repeat(new BoneWeight{boneIndex0=Array.IndexOf(names,"Head"),weight0=1},pos.Length).ToArray();
        else{
            mesh.boneWeights=targets.Select(surface.Skin).ToArray();
            var delta=new Vector3[body.vertexCount];
            for(int j=0;j<body.blendShapeCount;j++){
                int frames=body.GetBlendShapeFrameCount(j);
                if(frames==0)continue;
                body.GetBlendShapeFrameVertices(j,frames-1,delta,null,null);
                if(!targets.Any(t=>t.Sample(delta).sqrMagnitude>1e-12f))continue;
                for(int f=0;f<frames;f++){
                    body.GetBlendShapeFrameVertices(j,f,delta,null,null);
                    mesh.AddBlendShapeFrame(body.GetBlendShapeName(j),body.GetBlendShapeFrameWeight(j,f),targets.Select(t=>t.Sample(delta)).ToArray(),null,null);
                }
            }
            GarmentClearance.Repair(mesh,surface,.002f);
        }
        mesh.RecalculateNormals();mesh.RecalculateTangents();mesh.RecalculateBounds();
        Debug.Log("Seleka fit "+item.name+" "+mesh.bounds+" vertices="+mesh.vertexCount);
        AssetDatabase.CreateAsset(mesh,Root+"Meshes/"+item.name+".asset");
        return fitted[item.name]=mesh;
    }
    public static void Run(){
        var data=JsonUtility.FromJson<Data>(File.ReadAllText("seleka.json"));
        body=AssetDatabase.LoadAssetAtPath<Mesh>("Assets/Body.asset");
        names=File.ReadAllLines("Rig.txt").SkipWhile(s=>s.Trim()!="bones:").Skip(1).Take(78).Select(x=>x.Trim().Substring(2)).ToArray();
        surface=new GarmentSurface(body.vertices,body.normals,body.triangles,body.boneWeights);
        foreach(var path in new[]{"Materials","Meshes","Clothes","Props","Motions"})Directory.CreateDirectory(Root+path);
        AssetDatabase.Refresh();
        foreach(var info in data.materials){
            var m=new Material(Shader.Find("Standard"));
            if(info.tex!=""){
                m.mainTexture=AssetDatabase.LoadAssetAtPath<Texture2D>(Src+info.tex);
                if(!m.mainTexture)throw new Exception(info.tex);
            }
            m.color=new Color(info.color[0],info.color[1],info.color[2],1);
            m.SetFloat("_Glossiness",.23f);
            if(info.name.ToLowerInvariant().Contains("hair")){
                m.SetFloat("_Mode",1);m.SetFloat("_Cutoff",.38f);m.EnableKeyword("_ALPHATEST_ON");m.SetOverrideTag("RenderType","TransparentCutout");m.renderQueue=2450;
            }
            mats[info.id]=m;
            AssetDatabase.CreateAsset(m,Root+"Materials/"+info.name+".mat");
        }
        foreach(string clip in data.clips){
            var c=AssetDatabase.LoadAssetAtPath<AnimationClip>(Src+clip);
            Debug.Log("Seleka motion "+c.name+" human="+c.isHumanMotion+" duration="+c.length);
            if(c.isHumanMotion && !AssetDatabase.CopyAsset(Src+clip,Root+"Motions/"+Path.GetFileName(clip)))throw new Exception(clip);
        }
        int count=0;
        foreach(var item in data.props.Concat(data.items)){
            var go=new GameObject(item.name);
            try {
                Renderer r;
                string path;
                if(item.keep==null||item.keep.Length==0){
                    go.AddComponent<MeshFilter>().sharedMesh=AssetDatabase.LoadAssetAtPath<Mesh>(Src+item.mesh);
                    r=go.AddComponent<MeshRenderer>();path=Root+"Props/"+item.name+".prefab";
                }else{
                    var m=Convert(item);
                    r=go.AddComponent<SkinnedMeshRenderer>();
                    var outfit=go.AddComponent<SelestiaOutfit>();
                    outfit.garmentMesh=m;outfit.bones=names;outfit.bodyVertexCount=body.vertexCount;
                    outfit.coverage=GarmentCoverage.Bake(m);outfit.fitRevision=2;
                    outfit.morphs=Enumerable.Range(0,m.blendShapeCount).Select(m.GetBlendShapeName).ToArray();
                    outfit.packName="Seleka-san · NPC";outfit.setName=item.group;outfit.partName=item.name;outfit.partType=item.slot;
                    outfit.label=item.group+" / "+item.name+" #"+count;
                    path=Root+"Clothes/"+(count++).ToString("D2")+"_"+item.name+".prefab";
                }
                r.sharedMaterials=item.materials.Select(id=>mats[id]).ToArray();
                if(!PrefabUtility.SaveAsPrefabAsset(go,path))throw new Exception(path);
            }finally{Object.DestroyImmediate(go);}
        }
        AssetDatabase.SaveAssets();
        Debug.Log("Seleka build PASS "+count+" entries "+fitted.Count+" meshes "+mats.Count+" materials");
    }
}
