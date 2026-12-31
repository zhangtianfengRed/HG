using UnityEngine;
using System.Linq;
using System.Collections.Generic;

public static class SelestiaGlove {
    // Specific to Selestia_body in its local T pose. Cut between two upper-arm rings.
    public static Mesh Shell(Mesh body, IList<string> shapes, float gap) {
        if(body.vertexCount!=18601) throw new System.Exception("请使用原 Selestia 身体网格");
        var pos=body.vertices;
        var normals=body.normals;
        var uv=body.uv;
        var weights=body.boneWeights;
        var ids=new List<int>();
        var faces=new List<int>();
        var map=new Dictionary<int,int>();
        var tris=body.triangles;
        for(int i=0;i<tris.Length;i+=3){
            if(Mathf.Abs(pos[tris[i]].x)<.2025f || Mathf.Abs(pos[tris[i+1]].x)<.2025f || Mathf.Abs(pos[tris[i+2]].x)<.2025f) continue;
            for(int k=i;k<i+3;k++){
                int j=tris[k];
                if(!map.TryGetValue(j,out int index)){index=ids.Count;map.Add(j,index);ids.Add(j);}
                faces.Add(index);
            }
        }
        if(ids.Count==0) throw new System.Exception("未找到手臂");
        var m=new Mesh{name="Mesh"};
        m.vertices=ids.Select(j=>pos[j]+normals[j].normalized*gap).ToArray();
        m.normals=ids.Select(j=>normals[j]).ToArray();
        m.uv=ids.Select(j=>uv[j]).ToArray();
        m.triangles=faces.ToArray();
        m.bindposes=body.bindposes;
        m.boneWeights=ids.Select(j=>weights[j]).ToArray();
        var d=new Vector3[pos.Length];
        foreach(string name in shapes){
            int s=body.GetBlendShapeIndex(name);
            if(s<0) throw new System.Exception(name);
            for(int f=0;f<body.GetBlendShapeFrameCount(s);f++){
                body.GetBlendShapeFrameVertices(s,f,d,null,null);
                m.AddBlendShapeFrame(name,body.GetBlendShapeFrameWeight(s,f),ids.Select(j=>d[j]).ToArray(),null,null);
            }
        }
        m.RecalculateBounds();
        m.RecalculateTangents();
        return m;
    }
}
