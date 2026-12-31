using UnityEngine;
using System.Linq;
using System.Collections.Generic;

// Read-only snapshot. All displacement is applied to the imported vertex array.
public sealed class GarmentSurface {
    readonly Vector3[] p,n;
    readonly int[] t,faces;
    readonly BoneWeight[] weights;
    readonly Node root;
    class Node { public Bounds box; public int start,end; public Node left,right; }
    public struct Hit {
        public int a,b,c;
        public Vector3 w;
        public float sq;
        public Vector3 Sample(Vector3[] v)=>v[a]*w.x+v[b]*w.y+v[c]*w.z;
    }
    public GarmentSurface(Vector3[] vertices,Vector3[] normals,int[] triangles,BoneWeight[] skin){
        p=vertices;n=normals;t=triangles;weights=skin;
        faces=Enumerable.Range(0,t.Length/3).Select(i=>3*i).ToArray();
        if(faces.Length==0 || p.Length!=n.Length) throw new System.Exception("缺少身体三角面或法线");
        root=Build(0,faces.Length);
    }
    float Center(int i,int k)=>p[t[i]][k]+p[t[i+1]][k]+p[t[i+2]][k];
    Node Build(int start,int end){
        var box=new Bounds(p[t[faces[start]]],Vector3.zero);
        for(int i=start;i<end;i++) for(int j=0;j<3;j++) box.Encapsulate(p[t[faces[i]+j]]);
        var node=new Node{box=box,start=start,end=end};
        if(end-start>12){
            var size=box.size;
            int k=size.x>size.y?0:1;
            if(size.z>size[k]) k=2;
            System.Array.Sort(faces,start,end-start,Comparer<int>.Create((a,b)=>Center(a,k).CompareTo(Center(b,k))));
            int mid=(start+end)/2;
            node.left=Build(start,mid);node.right=Build(mid,end);
        }
        return node;
    }
    static void Edge(Vector3 x,Vector3 a,Vector3 b,Vector3 wa,Vector3 wb,ref float best,ref Vector3 w){
        var d=b-a;
        float u=Mathf.Clamp01(Vector3.Dot(x-a,d)/Mathf.Max(d.sqrMagnitude,1e-20f));
        float sq=(x-a-u*d).sqrMagnitude;
        if(sq<best){best=sq;w=Vector3.Lerp(wa,wb,u);}
    }
    void Search(Node node,Vector3 x,ref Hit h){
        if(node.box.SqrDistance(x)>=h.sq)return;
        if(node.left!=null){
            bool first=node.left.box.SqrDistance(x)<node.right.box.SqrDistance(x);
            Search(first?node.left:node.right,x,ref h);Search(first?node.right:node.left,x,ref h);return;
        }
        for(int i=node.start;i<node.end;i++){
            int f=faces[i],a=t[f],b=t[f+1],c=t[f+2];
            var ab=p[b]-p[a];var ac=p[c]-p[a];var ax=x-p[a];
            var normal=Vector3.Cross(ab,ac);
            float det=normal.sqrMagnitude;
            if(det<1e-22f) continue;
            float v=Vector3.Dot(Vector3.Cross(ax,ac),normal)/det;
            float u=Vector3.Dot(Vector3.Cross(ab,ax),normal)/det;
            var w=new Vector3(1-v-u,v,u);
            float sq=float.MaxValue;
            if(w.x>=0 && v>=0 && u>=0) sq=(ax-v*ab-u*ac).sqrMagnitude;
            else {
                Edge(x,p[a],p[b],Vector3.right,Vector3.up,ref sq,ref w);
                Edge(x,p[b],p[c],Vector3.up,Vector3.forward,ref sq,ref w);
                Edge(x,p[c],p[a],Vector3.forward,Vector3.right,ref sq,ref w);
            }
            if(sq<h.sq)h=new Hit{a=a,b=b,c=c,w=w,sq=sq};
        }
    }
    public Hit Find(Vector3 x){
        var h=new Hit{sq=float.MaxValue};Search(root,x,ref h);
        if(h.sq==float.MaxValue)throw new System.Exception("身体表面匹配失败");
        return h;
    }
    readonly Dictionary<int,float> mix=new Dictionary<int,float>();
    void Add(int id,float w){if(w>0)mix[id]=(mix.TryGetValue(id,out float old)?old:0)+w;}
    void Blend(BoneWeight b,float k){
        Add(b.boneIndex0,b.weight0*k);Add(b.boneIndex1,b.weight1*k);
        Add(b.boneIndex2,b.weight2*k);Add(b.boneIndex3,b.weight3*k);
    }
    public BoneWeight Skin(Hit h){
        mix.Clear(); Blend(weights[h.a],h.w.x);Blend(weights[h.b],h.w.y);Blend(weights[h.c],h.w.z);
        var b=new BoneWeight();float sum=0;int i=0;
        foreach(var pair in mix.OrderByDescending(z=>z.Value).Take(4)){
            sum+=pair.Value;
            switch(i++){
                case 0:b.boneIndex0=pair.Key;b.weight0=pair.Value;break;
                case 1:b.boneIndex1=pair.Key;b.weight1=pair.Value;break;
                case 2:b.boneIndex2=pair.Key;b.weight2=pair.Value;break;
                case 3:b.boneIndex3=pair.Key;b.weight3=pair.Value;break;
            }
        }
        if(sum<=0) throw new System.Exception("身体表面缺少骨骼权重");
        b.weight0/=sum;b.weight1/=sum;b.weight2/=sum;b.weight3/=sum;return b;
    }
    public Vector3 Normal(Hit h)=>h.Sample(n).normalized;
    public float Distance(Vector3 x,Hit h)=>Vector3.Dot(x-h.Sample(p),h.Sample(n).normalized);
    public Hit[] Fit(Vector3[] v,int[] tris,float gap,float reach){
        var ids=new Dictionary<Vector3,int>();
        var group=new int[v.Length];
        for(int i=0;i<v.Length;i++){
            if(!ids.TryGetValue(v[i],out int id)){id=ids.Count;ids.Add(v[i],id);}
            group[i]=id;
        }
        var hits=new Hit[v.Length];var offset=new Vector3[ids.Count];
        var sum=new Vector3[ids.Count];var count=new int[ids.Count];
        int before=0,after=0,far=0;
        const int iterations=7;
        for(int pass=0;pass<=iterations;pass++){
            for(int i=0;i<v.Length;i++){
                var h=hits[i]=Find(v[i]);float d=Distance(v[i],h);
                if(h.sq>reach*reach){if(pass==iterations)far++;continue;}
                if(d<-.0001f){if(pass==0)before++;if(pass==iterations)after++;}
                if(pass<iterations && d<gap)offset[group[i]]=h.Sample(n).normalized*Mathf.Min(.012f,gap-d);
            }
            if(pass==iterations)break;
            if(pass<3)for(int i=0;i<tris.Length;i+=3)for(int j=0;j<3;j++){
                int a=group[tris[i+j]],b=group[tris[i+(j+1)%3]];
                sum[a]+=offset[b];sum[b]+=offset[a];count[a]++;count[b]++;
            }
            for(int i=0;i<v.Length;i++){
                int g=group[i];
                v[i]+=count[g]>0?Vector3.Lerp(offset[g],sum[g]/count[g],.48f):offset[g];
            }
            System.Array.Clear(offset,0,offset.Length);System.Array.Clear(sum,0,sum.Length);System.Array.Clear(count,0,count.Length);
        }
        Debug.Log($"GarmentSurface vertices={v.Length} inward={before}->{after} outsideRange={far}");
        return hits;
    }
}


