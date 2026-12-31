using UnityEngine;
using System.Collections.Generic;

// Quantize in Selestia_body bind space, not in the animated pose.
public static class GarmentCoverage {
    public static int[] Bake(Mesh mesh){
        var v=mesh.vertices;var t=mesh.triangles;
        var cells=new HashSet<int>();
        void Mark(Vector3 p){
            var q=Vector3Int.RoundToInt(p/.018f);
            cells.Add(((q.x&1023)<<20)|((q.y&1023)<<10)|(q.z&1023));
        }
        foreach(var x in v)Mark(x);
        for(int i=0;i<t.Length;i+=3){
            var a=v[t[i]];var b=v[t[i+1]];var c=v[t[i+2]];
            Mark((a+b+c)/3);Mark((a+b)/2);Mark((b+c)/2);Mark((c+a)/2);
        }
        var result=new int[cells.Count];cells.CopyTo(result);System.Array.Sort(result);
        return result;
    }
    // Footwear sits over legwear. Coverage alone cannot distinguish layers.
    public static bool Conflict(SelestiaOutfit a,SelestiaOutfit b){
        if(a.partType==6 || b.partType==6)return a.partType==b.partType;
        if((a.partType==7)!=(b.partType==7))return false;
        if((a.partType==8)!=(b.partType==8))return false;
        const int footwear=5, legwear=3, bottoms=2;
        bool LegLayer(int type)=>type==legwear || type==bottoms;
        if((a.partType==footwear && LegLayer(b.partType)) ||
           (b.partType==footwear && LegLayer(a.partType)))return false;
        return Conflict(a.Coverage(),b.Coverage());
    }
    public static bool Conflict(int[] a,int[] b){
        int smaller=Mathf.Min(a.Length,b.Length);
        if(smaller==0)return false;
        // Small trims should coexist with the main garment.
        if(smaller<32 && Mathf.Max(a.Length,b.Length)>smaller*2)return false;
        int threshold=Mathf.CeilToInt(smaller*.32f),hits=0;
        for(int i=0,j=0;i<a.Length && j<b.Length;){
            if(a[i]<b[j])i++;
            else if(b[j]<a[i])j++;
            else {if(++hits>=threshold)return true;i++;j++;}
        }
        return false;
    }
}


