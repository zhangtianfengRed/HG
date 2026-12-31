using UnityEngine;
using UnityEditor;
using System;
using System.IO;
using System.Linq;
using Object=UnityEngine.Object;
public static class MissionsBuild {
    const string Root="Assets/Resources/Missions/";
    [Serializable] class Source {public Item[] items;}
    [Serializable] class Item {public string name,label,tex;public int slot;}
    [Serializable] class Geometry {public float[] p,uv;public int[] tri;}
    static void Save<T>(T data,string path) where T:Object{
        var old=AssetDatabase.LoadAssetAtPath<T>(path);
        if(old){EditorUtility.CopySerialized(data,old);EditorUtility.SetDirty(old);}
        else AssetDatabase.CreateAsset(data,path);
    }
    // Split long spans near the toe box and cuffs before projection, including shared edges.
    static void Refine(Geometry data,string name){
        if(name!="Shoes" && name!="Jacket")return;
        var p=Enumerable.Range(0,data.p.Length/3).Select(i=>new Vector3(data.p[i*3],data.p[i*3+1],data.p[i*3+2])).ToList();
        var uv=Enumerable.Range(0,data.uv.Length/2).Select(i=>new Vector2(data.uv[i*2],data.uv[i*2+1])).ToList();
        var index=new System.Collections.Generic.Dictionary<(int,int),int>();
        var faces=new System.Collections.Generic.List<int>();
        float Length(int i,int j){
            if(name=="Jacket" && Mathf.Max(Mathf.Abs(p[i].x),Mathf.Abs(p[j].x))<.39f)return 0;
            return (p[i]-p[j]).sqrMagnitude;
        }
        void Cut(int a,int b,int c){
            float ab=Length(a,b),bc=Length(b,c),ca=Length(c,a);
            if(Mathf.Max(ab,bc,ca)<=.017f*.017f){faces.Add(a);faces.Add(b);faces.Add(c);return;}
            if(bc>ab && bc>=ca){int tmp=a;a=b;b=c;c=tmp;}
            else if(ca>ab && ca>bc){int tmp=c;c=b;b=a;a=tmp;}
            var edge=(Mathf.Min(a,b),Mathf.Max(a,b));
            if(!index.TryGetValue(edge,out int mid)){
                mid=p.Count;index.Add(edge,mid);p.Add((p[a]+p[b])*.5f);uv.Add((uv[a]+uv[b])*.5f);
            }
            Cut(a,mid,c);Cut(mid,b,c);
        }
        for(int i=0;i<data.tri.Length;i+=3)Cut(data.tri[i],data.tri[i+1],data.tri[i+2]);
        data.p=p.SelectMany(t=>new[]{t.x,t.y,t.z}).ToArray();
        data.uv=uv.SelectMany(t=>new[]{t.x,t.y}).ToArray();
        data.tri=faces.ToArray();
    }
    // Fit each shoe around the entire forefoot rather than separate toe surfaces.
    static void FootShell(Vector3[] v,Vector3[] foot,float gap){
        foreach(int side in new[]{-1,1}){
            var points=foot.Where(p=>p.x*side>0 && p.z<.095f).ToArray();
            var planes=new System.Collections.Generic.List<Vector4>();
            for(int i=0;i<=16;i++)for(int j=0;j<32;j++){
                float a=i*Mathf.PI/16,b=j*Mathf.PI/16;
                var normal=new Vector3(Mathf.Sin(a)*Mathf.Cos(b),Mathf.Sin(a)*Mathf.Sin(b),Mathf.Cos(a));
                float boundary=points.Max(p=>Vector3.Dot(p,normal));
                planes.Add(new Vector4(normal.x,normal.y,normal.z,boundary));
            }
            for(int i=0;i<v.Length;i++){
                var pt=v[i];
                if(pt.x*side<=0)continue;
                float best=float.MinValue;Vector3 n=Vector3.zero;
                foreach(var plane in planes){
                    float d=Vector3.Dot(pt,plane)-plane.w;
                    if(d>best){best=d;n=plane;}
                }
                if(best<gap)v[i]+=n*(gap-best);
            }
        }
    }
    public static void Run(){
        var root=AssetDatabase.LoadAssetAtPath<GameObject>("Assets/SelekaTestRig.prefab");
        var skin=SelestiaOutfit.Body(root.transform);
        var body=skin.sharedMesh;
        var names=skin.bones.Select(x=>x.name).ToArray();
        var surf=new GarmentSurface(body.vertices,body.normals,body.triangles,body.boneWeights);
        var foot=body.vertices.Where(p=>p.z<.11f).ToArray();
        Debug.Log("Foot extents "+foot.Min(x=>x.z)+" "+foot.Min(x=>x.y)+" "+foot.Max(x=>x.y)+" width "+foot.Max(x=>x.x));
        foreach(string dir in new[]{"Clothes","Materials","Meshes"})Directory.CreateDirectory(Root+dir);
        AssetDatabase.Refresh();
        foreach(var item in JsonUtility.FromJson<Source>(File.ReadAllText("missions.json")).items){
            var data=JsonUtility.FromJson<Geometry>(File.ReadAllText(item.name+".json"));
            Refine(data,item.name);
            var v=Enumerable.Range(0,data.p.Length/3).Select(i=>new Vector3(data.p[i*3],data.p[i*3+1],data.p[i*3+2])).ToArray();
            bool shoes=item.name=="Shoes";
            bool socks=item.name=="Socks";
            float gap=shoes?.0055f:socks?.0018f:item.slot==8?.0022f:item.name=="Jacket"?.007f:.0045f;
            if(shoes||socks){
                float yMin=v.Min(x=>x.y), zMin=v.Min(x=>x.z),zFoot=foot.Min(p=>p.z), yToe=foot.Min(p=>p.y);
                for(int i=0;i<v.Length;i++){
                    float weight=1-Mathf.SmoothStep(0,1,Mathf.InverseLerp(.075f,.17f,v[i].z));
                    v[i].z+=Mathf.Max(0,1-Mathf.InverseLerp(zMin,.09f,v[i].z))*(zFoot-gap-zMin);
                    v[i].y+=weight*Mathf.InverseLerp(0,yMin,v[i].y)*(yToe-yMin-gap);
                }
            }
            if(shoes)FootShell(v,foot,gap);
            if(item.name=="Jacket"){
                float wrist=Mathf.Abs(body.bindposes[Array.IndexOf(names,"Hand_L")].inverse.m03);
                float max=v.Max(q=>Mathf.Abs(q.x));
                for(int i=0;i<v.Length;i++)
                    v[i].x-=Mathf.Sign(v[i].x)*Mathf.InverseLerp(wrist*.7f,max,Mathf.Abs(v[i].x))*(max-wrist+.009f);
            }
            var hit=surf.Fit(v,data.tri,gap,.045f);
            var m=new Mesh{name=item.name};
            m.vertices=v;m.uv=Enumerable.Range(0,v.Length).Select(i=>new Vector2(data.uv[i*2],data.uv[i*2+1])).ToArray();
            m.triangles=data.tri;m.bindposes=body.bindposes;
            m.boneWeights=hit.Select(surf.Skin).ToArray();
            var delta=new Vector3[body.vertexCount];
            for(int j=0;j<body.blendShapeCount;j++){
                int count=body.GetBlendShapeFrameCount(j);
                if(count==0)continue;
                body.GetBlendShapeFrameVertices(j,count-1,delta,null,null);
                if(!hit.Any(t=>t.Sample(delta).sqrMagnitude>1e-12f))continue;
                for(int f=0;f<count;f++){
                    body.GetBlendShapeFrameVertices(j,f,delta,null,null);
                    m.AddBlendShapeFrame(body.GetBlendShapeName(j),body.GetBlendShapeFrameWeight(j,f),hit.Select(t=>t.Sample(delta)).ToArray(),null,null);
                }
            }
            int residual=GarmentClearance.Repair(m,surf,gap);
            for(int round=0;round<2 && residual>0;round++){
                int n=GarmentClearance.Repair(m,surf,gap);
                if(n>=residual)break;
                residual=n;
            }
            if(residual>0){
                var pts=m.vertices;var suspect=new System.Collections.Generic.List<Vector3>();
                for(int j=0;j<data.tri.Length;j+=3){
                    var a=pts[data.tri[j]];var b=pts[data.tri[j+1]];var c=pts[data.tri[j+2]];
                    foreach(var x in new[]{(a+b)/2,(a+c)/2,(b+c)/2,(a+b+c)/3}){
                        var h=surf.Find(x);if(h.sq<.012f*.012f && surf.Distance(x,h)<-.0001f)suspect.Add(x);
                    }
                }
                if(suspect.Count>0)Debug.Log("Missions residual "+item.name+" "+suspect.Count+" min="+suspect.Aggregate(Vector3.Min).ToString("F4")+" max="+suspect.Aggregate(Vector3.Max).ToString("F4"));
            }
            m.RecalculateBounds();m.RecalculateNormals();m.RecalculateTangents();
            var p=Root+"Meshes/"+item.name+".asset";
            Save(m,p);
            var texture=AssetDatabase.LoadAssetAtPath<Texture2D>(Root+"Textures/"+item.tex);
            if(!texture)throw new Exception(item.tex);
            var material=new Material(Shader.Find("Standard")){name=item.name,mainTexture=texture};
            material.SetFloat("_Glossiness",.21f);
            var mp=Root+"Materials/"+item.name+".mat";
            Save(material,mp);
            var go=new GameObject(item.name);
            try{
                go.AddComponent<SkinnedMeshRenderer>().sharedMaterial=AssetDatabase.LoadAssetAtPath<Material>(mp);
                var c=go.AddComponent<SelestiaOutfit>();
                c.garmentMesh=AssetDatabase.LoadAssetAtPath<Mesh>(p);
                c.bones=names;c.bodyVertexCount=body.vertexCount;c.fitRevision=2;
                c.coverage=GarmentCoverage.Bake(m);c.partName=item.label;c.partType=item.slot;
                c.packName="Secret Missions";c.setName="Eyo";c.label=item.name;
                c.morphs=Enumerable.Range(0,m.blendShapeCount).Select(m.GetBlendShapeName).ToArray();
                if(!PrefabUtility.SaveAsPrefabAsset(go,Root+"Clothes/"+item.name+".prefab"))throw new Exception(p);
                Debug.Log("Missions garment "+item.name+" vertices="+v.Length+" shapes="+m.blendShapeCount+" bounds="+m.bounds);
            }finally{Object.DestroyImmediate(go);}
        }
        AssetDatabase.SaveAssets();Debug.Log("MissionsBuild PASS");
    }
}
