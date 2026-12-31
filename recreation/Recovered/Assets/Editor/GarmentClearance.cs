using UnityEngine;
using UnityEditor;
using System.Collections.Generic;
using ExposureUnnoticed2.Object3D.IngameManager;

public static class GarmentClearance {
    // Test face interiors and edges. Share corrections between UV seam duplicates.
    public static int Repair(Mesh mesh,GarmentSurface surface,float gap=.002f){
        if(gap<=0)return 0;
        var p=mesh.vertices;var t=mesh.triangles;
        var weld=new Dictionary<Vector3,int>();
        var id=new int[p.Length];
        for(int i=0;i<p.Length;i++){
            if(!weld.TryGetValue(p[i],out int j)){j=weld.Count;weld.Add(p[i],j);}
            id[i]=j;
        }
        var moves=new Vector3[weld.Count];var origin=mesh.vertices;
        int before=0,bad=0;
        for(int pass=0;pass<=3;pass++){
            System.Array.Clear(moves,0,moves.Length);bad=0;
            void Check(int a,int b,int c){
                var x=c<0?(p[a]+p[b])*.5f:(p[a]+p[b]+p[c])/3;
                var h=surface.Find(x);
                if(h.sq>.012f*.012f)return;
                float distance=surface.Distance(x,h);
                if(distance<-.0001f)bad++;
                if(pass==3 || distance>=gap*.65f)return;
                var push=surface.Normal(h)*Mathf.Min(.003f,gap*.65f-distance);
                void Offer(int k){int j=id[k];if(moves[j].sqrMagnitude<push.sqrMagnitude)moves[j]=push;}
                Offer(a);Offer(b);if(c>=0)Offer(c);
            }
            for(int i=0;i<t.Length;i+=3){
                int a=t[i],b=t[i+1],c=t[i+2];
                Check(a,b,c);Check(a,b,-1);Check(b,c,-1);Check(c,a,-1);
            }
            if(pass==0)before=bad;
            if(pass==3)break;
            for(int i=0;i<p.Length;i++)p[i]=origin[i]+Vector3.ClampMagnitude(p[i]+moves[id[i]]-origin[i],.006f);
        }
        Debug.Log($"FaceClearance {mesh.vertexCount} inwardSamples={before}->{bad}");
        if(bad>=before)return before;
        mesh.vertices=p;mesh.RecalculateBounds();mesh.RecalculateNormals();
        if(mesh.uv.Length==p.Length)mesh.RecalculateTangents();
        return bad;
    }
    public static string Upgrade(string folder="Assets/Resources/GearImports"){
        var body=SelestiaOutfit.Body(AssetReferencer.Catalog.Player.transform).sharedMesh;
        var surface=new GarmentSurface(body.vertices,body.normals,body.triangles,body.boneWeights);
        int count=0,remaining=0;

        if(!AssetDatabase.IsValidFolder(folder))return "还没有导入件";
        var paths=AssetDatabase.FindAssets("t:Prefab",new[]{folder});
        try{
            for(int i=0;i<paths.Length;i++){
                var path=AssetDatabase.GUIDToAssetPath(paths[i]);
                var asset=AssetDatabase.LoadAssetAtPath<GameObject>(path);
                var item=asset.GetComponent<SelestiaOutfit>();
                if(!item || item.fitRevision>=2 || !item.garmentMesh)continue;
                if(AssetDatabase.GetAssetPath(item.garmentMesh)!=path.Substring(0,path.LastIndexOf('/'))+"/Mesh.asset")continue;
                if(!Application.isBatchMode && EditorUtility.DisplayCancelableProgressBar("修正历史导入件",item.label,(float)i/paths.Length))break;
                var obj=PrefabUtility.LoadPrefabContents(path);
                try{
                    var copy=obj.GetComponent<SelestiaOutfit>();
                    var mesh=copy.garmentMesh;
                    remaining+=Repair(mesh,surface);
                    copy.coverage=GarmentCoverage.Bake(mesh);copy.fitRevision=2;
                    EditorUtility.SetDirty(mesh);
                    if(!PrefabUtility.SaveAsPrefabAsset(obj,path))throw new System.Exception(path);
                    count++;
                }finally{PrefabUtility.UnloadPrefabContents(obj);}
            }
        }finally{AssetDatabase.SaveAssets();EditorUtility.ClearProgressBar();}
        return $"已更新 {count} 件，静态检查仍有 {remaining} 个疑似穿入采样点。";
    }
}

