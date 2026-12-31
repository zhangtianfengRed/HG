using UnityEngine;
using UnityEditor;
using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using ExposureUnnoticed2.Object3D.IngameManager;

public static class SelestiaFit {
    [Serializable] public class Source {
        public bool hs2Rest;
        public float[] positions,uv,normals,rotation;
        public Part[] parts;
    }
    [Serializable] public class Part {
        public string file;
        public int[] indices;
        public float sx,sy,ox,oy,dx,dy;
        public bool metal,ao,detail,clip,masked,bump,packed,surface,preview;
        public float[] palette;
    }
    public static readonly string[] References={"Selestia_body","Selestia_underwear_bra","Selestia_underwear_panty","Selestia_costume_stocking (1)","Selestia_costume_glove","Selestia_costume_shoes"};
    // Only for verified HS2 bind frames. Every part uses the same mapping,
    // including sleeves, short socks and separate shoe decorations.
    static void AlignRig(Vector3[] vertices,SkinnedMeshRenderer body,Vector3 scale,Vector3 offset){
        var bones=body.bones;
        var poses=body.sharedMesh.bindposes;
        Vector3 Anchor(string name){
            int i=Array.FindIndex(bones,x=>x && x.name==name);
            if(i<0)throw new Exception("缺少定位骨骼 "+name);
            var p=poses[i].inverse.MultiplyPoint3x4(Vector3.zero);
            return new Vector3(Mathf.Abs(p.x),p.z,-p.y);
        }
        var ankle=Anchor("Foot_L");var knee=Anchor("LowerLeg_L");var hip=Anchor("UpperLeg_L");
        var arm=Anchor("UpperArm_L");var elbow=Anchor("LowerArm_L");var wrist=Anchor("Hand_L");
        var chest=Anchor("Chest");var neck=Anchor("Neck");
        float[] sy={0,.96f,5.64f,9.84f,12.64f,14.78f,15.12f,15.94f};
        float[] ty={0,ankle.y,knee.y,hip.y,chest.y,arm.y,neck.y,Anchor("Head").y};
        float[] dz={ankle.z+.0328f,ankle.z+.0328f,knee.z+.0176f,hip.z+.024f,0,0,neck.z+.0264f,.018f};
        for(int i=0;i<vertices.Length;i++){
            var v=vertices[i];
            int j=0;while(j<sy.Length-2 && v.y>sy[j+1])j++;
            float t=(v.y-sy[j])/(sy[j+1]-sy[j]);
            float y=Mathf.LerpUnclamped(ty[j],ty[j+1],t);
            float z=v.z*.08f+Mathf.Lerp(dz[j],dz[j+1],t);
            float x=Mathf.Abs(v.x);
            float width=hip.x/.88f;
            float side=x*width;
            if(v.y<9.84f)side+=Mathf.Clamp01(x/.88f)*(Mathf.Lerp(ankle.x,hip.x,v.y/9.84f)-hip.x);
            float limb=Mathf.SmoothStep(0,1,Mathf.InverseLerp(1.28f,2.04f,x))*Mathf.SmoothStep(0,1,Mathf.InverseLerp(12.6f,14.1f,v.y));
            float along=x<3.95f?Mathf.LerpUnclamped(arm.x,elbow.x,(x-1.30f)/2.65f):Mathf.LerpUnclamped(elbow.x,wrist.x,(x-3.95f)/2.05f);
            side=Mathf.Lerp(side,along,limb);
            y=Mathf.Lerp(y,arm.y+(v.y-14.78f)*.076f,limb);
            z=Mathf.Lerp(z,elbow.z+(v.z+.39f)*.076f,limb);
            var local=Vector3.Scale(new Vector3(Mathf.Sign(v.x)*side,-z,y),new Vector3(scale.x,scale.z,scale.y));
            vertices[i]=body.transform.TransformPoint(local)+offset;
        }
    }
    static Bounds Box(IEnumerable<Vector3> vertices){
        var box=new Bounds(vertices.First(),Vector3.zero);
        foreach(var x in vertices)box.Encapsulate(x);
        return box;
    }
    static Vector3 Read(float[] a,int i)=>new Vector3(a[i*3],a[i*3+1],a[i*3+2]);
    public static string Build(string dir,string label,int template,Vector3 rotation,Vector3 scale,Vector3 shift,float margin,bool transfer,bool cutout,bool gloveShell=false,float reach=.035f,string packName="",string setName="",string partName="") {
        var data=JsonUtility.FromJson<Source>(File.ReadAllText(Path.Combine(dir,"mesh.json")));
        var root=AssetReferencer.Catalog.Player.transform;
        var body=SelestiaOutfit.Body(root);
        var reference=root.GetComponentsInChildren<SkinnedMeshRenderer>(true).FirstOrDefault(x=>x.name==References[template] && x.sharedMesh);
        if(!reference) throw new Exception("缺少参考网格 "+References[template]);
        Mesh skin=body.sharedMesh;
        var weights=skin.boneWeights;
        var target=skin.vertices;
        if(weights.Length!=target.Length || target.Length==0) throw new Exception("无法读取身体蒙皮");
        if(scale.x<=0 || scale.y<=0 || scale.z<=0) throw new Exception("缩放必须大于零");
        
        var q=data.rotation;
        var rot=Quaternion.Euler(rotation)*new Quaternion(q[0],q[1],q[2],q[3]);
        var v=new Vector3[data.positions.Length/3];
        if(v.Length<3) throw new Exception("网格为空");
        for(int i=0;i<v.Length;i++) v[i]=rot*Read(data.positions,i);
        var src=new Bounds(v[0],Vector3.zero);
        foreach(var pos in v) src.Encapsulate(pos);
        var refV=reference.sharedMesh.vertices;
        var dst=new Bounds(reference.transform.TransformPoint(refV[0]),Vector3.zero);
        foreach(var pos in refV) dst.Encapsulate(reference.transform.TransformPoint(pos));
        var points=target.Select(x=>body.transform.TransformPoint(x)).ToArray();
        var normals=skin.normals.Select(x=>body.transform.TransformDirection(x).normalized).ToArray();
        var surface=new GarmentSurface(points,normals,skin.triangles,weights);
        if(data.hs2Rest && Quaternion.Angle(rot,Quaternion.identity)<.1f && !gloveShell){
            AlignRig(v,body,scale,shift);
            Debug.Log("HS2 rig alignment "+label);
        } else {
        // Paired items must not scale the empty space between left and right limbs.
        bool paired=template>=3 && src.min.x<0 && src.max.x>0;
        if(paired) foreach(var part in data.parts){
            var indices=part.indices;
            if(indices.Length%3!=0 || indices.Any(j=>j<0 || j>=v.Length))throw new Exception("三角面索引错误");
            for(int i=0;i<indices.Length && paired;i+=3){
                bool side=v[indices[i]].x<src.center.x;
                if((v[indices[i+1]].x<src.center.x)!=side || (v[indices[i+2]].x<src.center.x)!=side) paired=false;
            }
        }
        var left=dst; var right=dst;
        var srcL=src;var srcR=src;
        if(paired){
            var sample=refV.Select(x=>reference.transform.TransformPoint(x)).ToArray();
            if(template==4){
                float cuff=sample.Min(x=>Mathf.Abs(x.x-dst.center.x));
                sample=points.Where(x=>Mathf.Abs(x.x-dst.center.x)>=cuff).ToArray();
            }
            left=Box(sample.Where(x=>x.x<dst.center.x));right=Box(sample.Where(x=>x.x>=dst.center.x));
            srcL=Box(v.Where(x=>x.x<src.center.x));srcR=Box(v.Where(x=>x.x>=src.center.x));
        }
        for(int i=0;i<v.Length;i++){
            bool l=v[i].x<src.center.x;
            var from=paired?(l?srcL:srcR):src;
            var to=paired?(l?left:right):dst;
            var ratio=to.size;
            for(int k=0;k<3;k++) ratio[k]=from.size[k]>.00001f ? ratio[k]/from.size[k]:1;
            v[i]=to.center+shift+Vector3.Scale(v[i]-from.center,Vector3.Scale(ratio,scale));
        }
        }
        var faces=data.parts.SelectMany(x=>x.indices).ToArray();
        if(data.parts.Any(x=>x.indices.Length%3!=0) || faces.Any(j=>j<0 || j>=v.Length)) throw new Exception("三角面索引错误");
        var map=surface.Fit(v,faces,margin,reach);
        for(int i=0;i<v.Length;i++) v[i]=body.transform.InverseTransformPoint(v[i]);
        var mesh=new Mesh{name="Fitted"};
        mesh.indexFormat=UnityEngine.Rendering.IndexFormat.UInt32;
        mesh.vertices=v;
        if(data.uv.Length==v.Length*2)
            mesh.uv=Enumerable.Range(0,v.Length).Select(i=>new Vector2(data.uv[2*i],data.uv[2*i+1])).ToArray();
        mesh.subMeshCount=data.parts.Length;
        for(int i=0;i<data.parts.Length;i++) {
            var tris=data.parts[i].indices;
            if(tris.Length%3!=0 || tris.Any(x=>x<0 || x>=v.Length)) throw new Exception("三角面索引错误");
            mesh.SetTriangles(tris,i);
        }
        mesh.bindposes=skin.bindposes;
        mesh.boneWeights=map.Select(surface.Skin).ToArray();
        mesh.RecalculateBounds(); mesh.RecalculateNormals();
        if(mesh.uv.Length!=0) mesh.RecalculateTangents();
        var morphs=new List<string>();
        if(transfer) {
            var delta=new Vector3[target.Length];
            for(int i=0;i<skin.blendShapeCount;i++) {
                int frames=skin.GetBlendShapeFrameCount(i);
                if(frames==0) continue;
                skin.GetBlendShapeFrameVertices(i,frames-1,delta,null,null);
                if(!map.Any(j=>j.Sample(delta).sqrMagnitude>1e-12f)) continue;
                string name=skin.GetBlendShapeName(i);
                for(int j=0;j<frames;j++) {
                    skin.GetBlendShapeFrameVertices(i,j,delta,null,null);
                    mesh.AddBlendShapeFrame(name,skin.GetBlendShapeFrameWeight(i,j),map.Select(p=>p.Sample(delta)).ToArray(),null,null);
                }
                morphs.Add(name);
            }
        }
        if(gloveShell) {
            if(template!=4 || data.parts.Length!=1 || !string.IsNullOrEmpty(data.parts[0].file))
                throw new Exception("贴身重建仅支持无主贴图的单材质长手套，请关闭贴身重建后再转换。");
            UnityEngine.Object.DestroyImmediate(mesh);
            mesh=SelestiaGlove.Shell(skin,morphs,Mathf.Clamp(margin,.0005f,.003f));
        }
        GarmentClearance.Repair(mesh,new GarmentSurface(target,skin.normals,skin.triangles,weights),margin);
        const string dest="Assets/Resources/GearImports";
        Directory.CreateDirectory(dest);
        AssetDatabase.Refresh();
        string folder=AssetDatabase.GenerateUniqueAssetPath(dest+"/Outfit");
        string guid=AssetDatabase.CreateFolder(dest,Path.GetFileName(folder));
        folder=AssetDatabase.GUIDToAssetPath(guid);
        if(string.IsNullOrEmpty(folder)) throw new Exception("无法创建目录");
        var obj=new GameObject("Outfit");
        try {
            AssetDatabase.CreateAsset(mesh,folder+"/Mesh.asset");
            var mats=new Material[data.parts.Length];
            for(int i=0;i<mats.Length;i++) {
                var p=data.parts[i];
                var mat=mats[i]=new Material(Shader.Find("Standard"));
                if(!string.IsNullOrEmpty(p.file)) {
                    if(p.file!="tex"+i+".png") throw new Exception("材质文件名异常");
                    string path=folder+"/"+p.file;
                    File.Copy(Path.Combine(dir,p.file),path);
                    AssetDatabase.ImportAsset(path,ImportAssetOptions.ForceSynchronousImport);
                    mat.mainTexture=AssetDatabase.LoadAssetAtPath<Texture2D>(path);
                    mat.mainTextureScale=new Vector2(p.sx,p.sy);
                    mat.mainTextureOffset=new Vector2(p.ox,p.oy);
                }
                Texture2D LoadMap(string kind,bool linear){
                    string name=kind+i+".png";
                    string asset=folder+"/"+name;
                    File.Copy(Path.Combine(dir,name),asset);
                    AssetDatabase.ImportAsset(asset,ImportAssetOptions.ForceSynchronousImport);
                    var importer=(TextureImporter)AssetImporter.GetAtPath(asset);
                    if(importer.sRGBTexture==linear){importer.sRGBTexture=!linear;importer.SaveAndReimport();}
                    return AssetDatabase.LoadAssetAtPath<Texture2D>(asset);
                }
                if(p.surface && p.palette!=null && p.palette.Length==20){
                    var shader=Shader.Find("Recovered/HS2 Fabric");
                    if(!shader || !shader.isSupported)throw new Exception("HS2 Fabric shader unavailable");
                    mat.shader=shader;
                    var metal=Vector4.zero;var gloss=Vector4.zero;
                    string[] dyes={"_Color","_DyeR","_DyeG","_DyeB"};
                    for(int k=0;k<4;k++){
                        int j=k*5;var c=p.palette;
                        mat.SetColor(dyes[k],new Color(c[j],c[j+1],c[j+2],1));
                        metal[k]=c[j+3];gloss[k]=c[j+4];
                    }
                    mat.SetVector("_Metal",metal);mat.SetVector("_Gloss",gloss);
                    if(p.masked)mat.SetTexture("_Mask",LoadMap("mask",true));
                    if(p.metal)mat.SetTexture("_MetalMap",LoadMap("metal",true));
                    if(p.ao)mat.SetTexture("_AO",LoadMap("ao",true));
                    if(p.bump){
                        mat.SetTexture("_NormalMap",LoadMap("bump",true));
                        mat.SetFloat("_Packed",p.packed?1:0);
                        mat.SetFloat("_Strength",.55f);
                    }
                    if(p.detail){
                        mat.SetTexture("_Weave",LoadMap("detail",true));
                        mat.SetTextureScale("_Weave",new Vector2(p.dx,p.dy));
                    }
                    if(p.preview)mat.SetTexture("_Preview",AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Restored/HS2FullPreview.png"));
                    mat.SetFloat("_Cutoff",cutout || p.clip?.5f:0f);
                } else {
                if(p.metal){
                    mat.SetTexture("_MetallicGlossMap",LoadMap("metal",true));
                    mat.EnableKeyword("_METALLICGLOSSMAP");
                }
                if(p.ao)mat.SetTexture("_OcclusionMap",LoadMap("ao",true));
                if(p.detail){
                    mat.SetTexture("_DetailAlbedoMap",LoadMap("detail",false));
                    mat.SetTextureScale("_DetailAlbedoMap",new Vector2(p.dx,p.dy));
                    mat.EnableKeyword("_DETAIL_MULX2");
                }
                if(cutout || p.clip) {
                    mat.SetFloat("_Mode",1); mat.EnableKeyword("_ALPHATEST_ON");
                    mat.SetOverrideTag("RenderType","TransparentCutout"); mat.renderQueue=2450;
                }
                }
                AssetDatabase.CreateAsset(mat,folder+"/Material"+i+".mat");
            }
            var r=obj.AddComponent<SkinnedMeshRenderer>();
            r.sharedMaterials=mats;
            var item=obj.AddComponent<SelestiaOutfit>();
            item.fitRevision=2;
            item.coverage=GarmentCoverage.Bake(mesh);
            item.garmentMesh=mesh; // Bind supplies bones first.
            item.packName=packName;item.setName=setName;item.partName=partName;item.partType=template;
            item.label=label; item.bodyVertexCount=target.Length;
            item.bones=body.bones.Select(b=>b?b.name:"").ToArray();
            item.morphs=morphs.ToArray();
            string prefab=folder+"/Outfit.prefab";
            if(!PrefabUtility.SaveAsPrefabAsset(obj,prefab)) throw new Exception("无法保存预制体");
            AssetDatabase.SaveAssets();
            Debug.Log($"SelestiaFit {prefab} vertices={mesh.vertexCount} shapes={morphs.Count} missingTextures={mats.Count(m=>!m.mainTexture)}");
            return prefab;
        } finally { UnityEngine.Object.DestroyImmediate(obj); }
    }
}













