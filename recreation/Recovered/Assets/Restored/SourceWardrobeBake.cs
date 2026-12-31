#if UNITY_EDITOR
using System;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;

// Shared with the editor importers only. All donor buffers are consumed here, never on Equip.
public sealed partial class SourceWardrobe {
#pragma warning disable 0649
    [Serializable] class BakeTrack { public string part; public int axis; public float[] weights; }
    [Serializable] class BakeClip {
        public string part,id,sync;
        public long offset;
        public int length,frames;
        public bool manual;
        public BakeTrack[] tracks;
    }
    [Serializable] class TextureRecipe { public Image info,tail; public string file,mipFile; }
    [Serializable] class Binding { public string id,file; }
    [Serializable] class MaterialRecipe {
        public Surface surface;
        public UrpProfile profile;
        public Binding[] bindings;
        public string template;
        public bool cloth;
    }
    [Serializable] class MeshRecipe {
        public string source,rigFile,fabric;
        public string[] files;
        public Part part;
        public Basis basis;
        public Panel panel;
        public bool local,floor,follow,hair;
        public int headIndex;
        public StateShape[] controls;
        public BakeClip[] tracks;
    }
#pragma warning restore 0649
    Matrix4x4[] rigBind;
    readonly Dictionary<string,Basis> basis=new Dictionary<string,Basis>();
    readonly Dictionary<string,Panel> panels=new Dictionary<string,Panel>();

    public static Mesh ImportMesh(string path,string json,Action<string> depends,Func<Mesh> player){
        var r=JsonUtility.FromJson<MeshRecipe>(json);
        foreach(var file in r.files)depends(file);
        var owner=new SourceWardrobe(r.source,r.local);
        var key=r.part.id;
        RigPart spec=null;
        if(!r.floor){
            if(!string.IsNullOrEmpty(r.rigFile)){
                owner.native=JsonUtility.FromJson<RigSpec>(File.ReadAllText(r.rigFile));
                spec=owner.native.parts.First(p=>p.id==key);
                var bones=owner.native.joints;
                var matrices=new Matrix4x4[bones.Length];
                owner.rigBind=new Matrix4x4[bones.Length];
                for(int i=0;i<bones.Length;i++){
                    var j=bones[i];
                    var rotation=new Quaternion(j.rot[0],j.rot[1],j.rot[2],j.rot[3]).normalized;
                    var local=Matrix4x4.TRS(Vector(j.pos),rotation,Vector(j.scale));
                    matrices[i]=j.parent<0?local:matrices[j.parent]*local;
                    owner.rigBind[i]=matrices[i].inverse;
                }
            }else{
                owner.bind=player().bindposes;
                if(owner.bind.Length!=78)throw new InvalidDataException("衣柜绑定模板已变化");
            }
            owner.basis.Add(key,r.basis);
            if(r.follow)owner.panels.Add(key,r.panel);
            if(r.controls!=null)owner.states=new StateMap{controls=r.controls};
        }
        var mesh=new Mesh{name=r.source+" "+key};
        try{
            owner.ReadMesh(r.part,r.floor,mesh,spec);
            if(!r.floor){
                // Source animation indices precede all derived channels.
                owner.AddTracks(mesh,key,r.tracks??Array.Empty<BakeClip>());
                if(spec!=null)owner.SourceMorphs(mesh,spec);
                if(r.follow)owner.AddPanelShapes(mesh,key);
                owner.AddStateShapes(key,mesh);
                var contact=r.local && spec==null && !r.hair?ReadContacts(path,mesh,depends):null;
                if(r.local){
                    if(contact==null)BakeFigure(mesh);
                    else BakeFigure(mesh,null,contact);
                }
                if(!string.IsNullOrEmpty(r.fabric))owner.BakeFabric(mesh,r.fabric,contact);
                if(r.hair){
                    GearHairBake.Bake(mesh,(spec==null?owner.bind:owner.rigBind)[r.headIndex].inverse);
                }
            }
            return mesh;
        }catch{Dispose(mesh);throw;}
    }

    // Sparse contacts verified offline against the current local mesh and all its
    // colourways. A borrowed mesh can have a different fit from its supplier.
    sealed class Contacts {
        public readonly Dictionary<int,Vector3>[] figure=new Dictionary<int,Vector3>[figureLabels.Length];
        public readonly HashSet<int> pinned=new HashSet<int>();
    }
    static Contacts ReadContacts(string path,Mesh mesh,Action<string> depends){
        const string table="Assets/GearBake/ManakaContacts.bytes";
        depends(table);
        using(var reader=new BinaryReader(File.OpenRead(table))){
            if(reader.ReadInt32()!=1)throw new InvalidDataException(table);
            int count=reader.ReadInt32();
            for(int entry=0;entry<count;entry++){
                string key=reader.ReadString();
                int offset=reader.ReadInt32();
                if(key!=path)continue;
                reader.BaseStream.Position=offset;
                if(reader.ReadInt32()!=mesh.vertexCount)throw new InvalidDataException(path);
                int influences=reader.ReadInt32(),shapes=reader.ReadInt32(),pins=reader.ReadInt32();
                var vertices=mesh.vertices;
                // Reject stale sparse indices if a supplier has changed its geometry.
                int Vertex(){
                    int id=reader.ReadInt32();
                    var expected=new Vector3(reader.ReadSingle(),reader.ReadSingle(),reader.ReadSingle());
                    if((uint)id>=(uint)vertices.Length || !vertices[id].Equals(expected))
                        throw new InvalidDataException("衣料贴合数据需重新采样 "+path);
                    return id;
                }
                var result=new Contacts();
                if(influences>0){
                    var weights=mesh.boneWeights;
                    for(int i=0;i<influences;i++){
                        int id=Vertex();
                        weights[id]=new BoneWeight{
                            boneIndex0=reader.ReadByte(),boneIndex1=reader.ReadByte(),
                            boneIndex2=reader.ReadByte(),boneIndex3=reader.ReadByte(),
                            weight0=reader.ReadSingle(),weight1=reader.ReadSingle(),
                            weight2=reader.ReadSingle(),weight3=reader.ReadSingle()
                        };
                    }
                    mesh.boneWeights=weights;
                }
                for(int i=0;i<shapes;i++){
                    int id=Vertex(),axis=reader.ReadByte();
                    var channel=result.figure[axis]??(result.figure[axis]=new Dictionary<int,Vector3>());
                    channel.Add(id,new Vector3(reader.ReadSingle(),reader.ReadSingle(),reader.ReadSingle()));
                }
                for(int i=0;i<pins;i++)result.pinned.Add(Vertex());
                return result;
            }
        }
        return null;
    }

    // Imported displacement channels only. Keep waistbands, seams near the body,
    // upper sleeves and tight garments anchored. The original mesh stays intact.
    void BakeFabric(Mesh mesh,string role,Contacts contact){
        bool original=native!=null;
        float scale=1f;
        if(original){
            int hip=Array.FindIndex(native.joints,b=>b.drive=="Hips");
            if(hip<0)return;
            scale=Mathf.Clamp((rigBind[hip].inverse.m13-native.bareFloor)/.70f,.72f,1.5f);
        }
        var v=mesh.vertices;
        float Height(Vector3 p)=>original?(p.y-native.bareFloor)/scale:p.z;
        float low=Height(mesh.bounds.min),high=Height(mesh.bounds.max);
        if(high-low<.105f || low>.90f || high<.55f)return;
        float pinned=Mathf.Min(role=="Shirt"?.93f:.785f,high-.035f);
        if(pinned-low<.05f)return;
        var side=new Vector3[v.Length];
        var trail=new Vector3[v.Length];
        bool found=false;
        for(int i=0;i<v.Length;i++){
            float height=Height(v[i]);
            if(height>=pinned || (contact!=null && contact.pinned.Contains(i)))continue;
            float x=v[i].x/scale,z=original?v[i].z/scale:-v[i].y;
            float radius=Mathf.Sqrt(.72f*x*x+z*z);
            float free=Rise(radius,.116f,.205f)*Rise(Mathf.Abs(x),.36f,.245f);
            float fall=Rise(height,pinned,low);
            float amount=free*fall*scale*(role=="Shirt"?.007f:role=="Coat"?.022f:.029f);
            if(amount<.00001f)continue;
            found=true;
            // Rotate the free fabric around the body, keeping the radial clearance.
            side[i]=new Vector3(z,0,-x)*(amount/radius);
            trail[i]=new Vector3(0,-.32f*amount,-amount);
            if(!original){
                side[i]=new Vector3(side[i].x,-side[i].z,0);
                trail[i]=new Vector3(0,-trail[i].z,trail[i].y);
            }
        }
        if(!found)return;
        void Pair(string channel,Vector3[] offsets){
            mesh.AddBlendShapeFrame(channel+"+",100f,offsets,null,null);
            for(int i=0;i<offsets.Length;i++)offsets[i]=-offsets[i];
            mesh.AddBlendShapeFrame(channel+"-",100f,offsets,null,null);
        }
        Pair("FabricTurn",side);
        Pair("FabricTrail",trail);
    }

    // FigureDelta is linear in each dimension. Height is handled by the preview root.
    public static void BakeFigure(Mesh mesh,SkinnedMeshRenderer preset=null)=>BakeFigure(mesh,preset,null);
    static void BakeFigure(Mesh mesh,SkinnedMeshRenderer preset,Contacts contact){
        var rest=mesh.vertices;
        var delta=new Vector3[rest.Length];
        if(preset){
            if(preset.sharedMesh.vertexCount!=rest.Length || preset.sharedMesh.blendShapeCount!=mesh.blendShapeCount)
                throw new InvalidDataException("预览身体模板与原版不一致");
            for(int i=0;i<mesh.blendShapeCount;i++){
                float weight=preset.GetBlendShapeWeight(i);
                if(Mathf.Abs(weight)<.0001f || mesh.GetBlendShapeFrameCount(i)==0)continue;
                float full=mesh.GetBlendShapeFrameWeight(i,0);
                if(Mathf.Abs(full)<.0001f)continue;
                mesh.GetBlendShapeFrameVertices(i,0,delta,null,null);
                for(int j=0;j<rest.Length;j++)rest[j]+=delta[j]*(weight/full);
            }
        }
        var unit=new float[figureLabels.Length];
        for(int axis=0;axis<unit.Length;axis++){
            if(axis==1)continue;
            unit[axis]=1;
            bool used=false;
            for(int i=0;i<rest.Length;i++){
                delta[i]=FigureDelta(rest[i],unit);
                used|=delta[i].sqrMagnitude>0f;
            }
            unit[axis]=0;
            var channel=contact?.figure[axis];
            if(channel!=null){
                foreach(var pair in channel)delta[pair.Key]=pair.Value;
                used=delta.Any(d=>d.sqrMagnitude>0f);
            }
            if(!used)continue;
            mesh.AddBlendShapeFrame("Figure+"+axis,100f,delta,null,null);
            for(int i=0;i<rest.Length;i++)delta[i]=-delta[i];
            mesh.AddBlendShapeFrame("Figure-"+axis,100f,delta,null,null);
            if(axis==0){
                // Forward travel follows the fitted contact field. For tangential
                // travel, give adjacent clothing and skin the same displacement
                // across depth. Bind coordinates are X right, -Y forward, Z up.
                for(int i=0;i<delta.Length;i++)
                    delta[i]=new Vector3(0,-ChestTravel*Mathf.Clamp01(delta[i].y/.017f),0);
                void Pair(string name){
                    mesh.AddBlendShapeFrame(name,100f,delta,null,null);
                    for(int j=0;j<delta.Length;j++)delta[j]=-delta[j];
                    mesh.AddBlendShapeFrame(name+"-",100f,delta,null,null);
                }
                Pair(ChestChannel);
                for(int i=0;i<delta.Length;i++){
                    var p=rest[i];
                    float mask=Zone(p.z,.865f,.932f,1.004f,1.081f)*Rise(Mathf.Abs(p.x),.134f,.085f)*Rise(p.y,.01f,-.045f);
                    delta[i]=new Vector3(0,0,ChestTravel*mask);
                }
                Pair("ChestLift");
                for(int i=0;i<delta.Length;i++)delta[i]=new Vector3(-delta[i].z,0,0);
                Pair("ChestSide");
            }
        }
    }
    void ReadMesh(Part part,bool floor,Mesh mesh,RigPart nativePart){
        long offset=nativePart!=null?nativePart.offset:part.offset;
        int length=nativePart!=null?nativePart.length:part.length;
        using(var file=File.OpenRead(nativePart!=null?NativeFile("meshes.rxb"):PathOf(part.id.StartsWith("hw:")?"Shop/meshes.rxb":"meshes.rxb")))
        using(var r=new BinaryReader(file)){
            file.Position=offset;
            int n=r.ReadInt32();
            if(n<=0 || n>2000000)throw new InvalidDataException(part.id);
            float[] Floats(int count){
                var bytes=r.ReadBytes(count*4);var a=new float[count];Buffer.BlockCopy(bytes,0,a,0,count*4);return a;
            }
            var xyz=Floats(n*3);var st=Floats(n*2);var vertices=new Vector3[n];var uv=new Vector2[n];
            for(int i=0;i<n;i++){vertices[i]=new Vector3(xyz[i*3],xyz[i*3+1],xyz[i*3+2]);uv[i]=new Vector2(st[i*2],st[i*2+1]);}
            mesh.indexFormat=n>65535?IndexFormat.UInt32:IndexFormat.UInt16;
            mesh.vertices=vertices;mesh.uv=uv;
            if(part.extraUV){
                using(var fileUV=new BinaryReader(File.OpenRead(PathOf(part.id+".uv.bytes")))){
                    if(fileUV.BaseStream.Length!=16L*n)throw new InvalidDataException(part.id);
                    var uv1=new Vector2[n];var uv2=new Vector2[n];
                    for(int i=0;i<n;i++){
                        uv1[i]=new Vector2(fileUV.ReadSingle(),fileUV.ReadSingle());
                        uv2[i]=new Vector2(fileUV.ReadSingle(),fileUV.ReadSingle());
                    }
                    mesh.uv2=uv1;mesh.uv3=uv2;
                }
            }
            if(!floor){
                var b=r.ReadBytes(n*4);var w=Floats(n*4);var weights=new BoneWeight[n];
                for(int i=0;i<n;i++){
                    int j=4*i;
                    weights[i]=new BoneWeight{boneIndex0=b[j],boneIndex1=b[j+1],boneIndex2=b[j+2],boneIndex3=b[j+3],
                        weight0=w[j],weight1=w[j+1],weight2=w[j+2],weight3=w[j+3]};
                }
                mesh.bindposes=nativePart==null?bind:nativePart.palette.Select(i=>rigBind[i]).ToArray();
                mesh.boneWeights=weights;
            }
            int sub=r.ReadInt32();mesh.subMeshCount=sub;
            for(int i=0;i<sub;i++){
                int count=r.ReadInt32();int[] tri=new int[count];
                Buffer.BlockCopy(r.ReadBytes(count*4),0,tri,0,count*4);mesh.SetTriangles(tri,i,false);
            }
            if(file.Position!=offset+length)throw new InvalidDataException(part.id);
            if(floor || part.id.StartsWith("hw:"))mesh.RecalculateNormals();else ReadSurface(mesh,part.id,nativePart!=null);
            mesh.RecalculateBounds();mesh.RecalculateTangents();
        }
    }
    void AddTracks(Mesh mesh,string key,BakeClip[] clips){
        foreach(var clip in clips.Where(x=>x.part==key)){
            using(var file=File.OpenRead(PathOf("local.rxb")))
            using(var reader=new BinaryReader(file)){
                file.Position=clip.offset;
                int n=mesh.vertexCount;
                var delta=new Vector3[n];var v=new float[n*3];
                for(int i=0;i<clip.frames;i++){
                    Buffer.BlockCopy(reader.ReadBytes(n*12),0,v,0,n*12);
                    // Back to the source Y-up coordinates for the dedicated actor.
                    float scale=clip.manual || !string.IsNullOrEmpty(clip.sync) ? 1.13f : 1f;
                    for(int j=0;j<n;j++)delta[j]=native==null?new Vector3(v[3*j],v[3*j+1],v[3*j+2]):
                        new Vector3(v[3*j],v[3*j+2],-v[3*j+1])/scale;
                    mesh.AddBlendShapeFrame(clip.id,100f*(i+1)/clip.frames,delta,null,null);
                }
                if(file.Position!=clip.offset+clip.length)throw new InvalidDataException(clip.id);
            }
        }
        var tracks=clips.Where(a=>a.tracks!=null).SelectMany(a=>a.tracks).Where(t=>t.part==key).OrderBy(t=>t.axis);
        foreach(var t in tracks){
            if(t.weights.Length!=mesh.vertexCount || t.axis!=mesh.blendShapeCount)throw new InvalidDataException(key);
            for(int axis=0;axis<3;axis++){
                Vector3 unit=Vector3.zero;
                if(native==null)unit[axis]=.01f;
                else unit[axis==0?0:axis==1?2:1]=(axis==1 ? -.01f : .01f)/(axis==0 ? .802f : .8f);
                mesh.AddBlendShapeFrame("Local"+(axis+t.axis),100,t.weights.Select(w=>unit*w).ToArray(),null,null);
            }
        }
    }
    void SourceMorphs(Mesh mesh,RigPart spec){
        if(spec.shapes==null || spec.shapes.Length==0)return;
        using(var stream=File.OpenRead(NativeFile("shapes.rxb")))
        using(var reader=new BinaryReader(stream)){
            int n=mesh.vertexCount;
            foreach(var q in spec.shapes){
                stream.Position=q.offset;
                var a=new float[n*3];Buffer.BlockCopy(reader.ReadBytes(n*12),0,a,0,n*12);
                var d=new Vector3[n];
                for(int i=0;i<n;i++)d[i]=new Vector3(a[3*i],a[3*i+1],a[3*i+2]);
                mesh.AddBlendShapeFrame(q.name,100f,d,null,null);
            }
        }
    }
    void ReadSurface(Mesh mesh,string id,bool useSource){
        if(!basis.TryGetValue(id,out var q) || q.n!=mesh.vertexCount)throw new InvalidDataException("网格版本不匹配 "+id);
        panels.TryGetValue(id,out var panel);
        if(panel!=null && (useSource || panel.n!=q.n))throw new InvalidDataException(id);
        using(var file=File.OpenRead(ReviewFile(panel!=null?"follow.rxb":"surface.rxb")))
        using(var reader=new BinaryReader(file)){
            int n=q.n;
            if(!useSource && (panel!=null || q.fit>=0)){
                file.Position=panel!=null?panel.offset:q.fit;
                var p=new float[3*n];var f=new float[4*n];
                Buffer.BlockCopy(reader.ReadBytes(n*12),0,p,0,n*12);
                byte[] indices=reader.ReadBytes(n*4);
                Buffer.BlockCopy(reader.ReadBytes(n*16),0,f,0,n*16);
                var verts=new Vector3[n];var weights=new BoneWeight[n];
                for(int i=0;i<n;i++){
                    int j=i*4;
                    verts[i]=new Vector3(p[3*i],p[3*i+1],p[3*i+2]);
                    weights[i]=new BoneWeight{boneIndex0=indices[j],boneIndex1=indices[j+1],boneIndex2=indices[j+2],boneIndex3=indices[j+3],
                        weight0=f[j],weight1=f[j+1],weight2=f[j+2],weight3=f[j+3]};
                }
                mesh.vertices=verts;mesh.boneWeights=weights;
            }
            file.Position=panel!=null?panel.offset+32L*n:(useSource?q.native:q.player);
            var a=new short[3*n];Buffer.BlockCopy(reader.ReadBytes(n*6),0,a,0,n*6);
            var normals=new Vector3[n];
            for(int i=0;i<n;i++)normals[i]=new Vector3(a[3*i],a[3*i+1],a[3*i+2]).normalized;
            mesh.normals=normals;
        }
    }
    void AddPanelShapes(Mesh mesh,string id){
        if(!panels.TryGetValue(id,out var panel))return;
        using(var file=File.OpenRead(ReviewFile("follow.rxb")))
        using(var reader=new BinaryReader(file)){
            file.Position=panel.offset+38L*panel.n;
            // Footwear adds a third channel after the two torso tracks.
            for(int j=0;j<shapeInputs.Length && file.Position<panel.end;j++){
                int count=reader.ReadInt32();
                if(count<0 || count>panel.n || file.Position+16L*count>panel.end)throw new InvalidDataException(id);
                if(count==0){file.Position+=16L*count;continue;}
                var indices=new int[count];
                for(int k=0;k<count;k++)indices[k]=reader.ReadInt32();
                var delta=new Vector3[panel.n];
                for(int k=0;k<count;k++)delta[indices[k]]=new Vector3(reader.ReadSingle(),reader.ReadSingle(),reader.ReadSingle());
                // Append after equipment tracks so the source animation indices stay stable.
                mesh.AddBlendShapeFrame("Fit+"+shapeInputs[j],100f,delta,null,null);
                foreach(int index in indices)delta[index]=-delta[index];
                mesh.AddBlendShapeFrame("Fit-"+shapeInputs[j],100f,delta,null,null);
            }
            if(file.Position!=panel.end)throw new InvalidDataException(id);
        }
    }
    void AddStateShapes(string id,Mesh mesh){
        if(states==null || !states.controls.Any(x=>x.part==id))return;
        using(var file=File.OpenRead(ReviewFile("states.rxb")))
        using(var reader=new BinaryReader(file)){
            foreach(var shape in states.controls.Where(x=>x.part==id)){
                if(shape.n!=mesh.vertexCount)throw new InvalidDataException(id);
                file.Position=shape.offset;
                foreach(float weight in shape.weights){
                    var delta=new Vector3[shape.n];
                    for(int i=0;i<delta.Length;i++)delta[i]=new Vector3(reader.ReadSingle(),reader.ReadSingle(),reader.ReadSingle());
                    mesh.AddBlendShapeFrame("State/"+shape.label,weight,delta,null,null);
                }
            }
        }
    }
    static void ReadBlock(string path,Image info,byte[] data,int offset){
        using(var file=File.OpenRead(path)){
            file.Position=info.offset;
            using(var stream=new DeflateStream(file,CompressionMode.Decompress)){
                for(int i=0;i<info.size;){
                    int n=stream.Read(data,offset+i,info.size-i);
                    if(n==0)throw new EndOfStreamException(info.id);
                    i+=n;
                }
            }
        }
    }
    public static Texture ImportTexture(string json,Action<string> depends){
        var recipe=JsonUtility.FromJson<TextureRecipe>(json);
        var info=recipe.info;
        var tail=string.IsNullOrEmpty(recipe.mipFile)?null:recipe.tail;
        depends(recipe.file);
        if(tail!=null)depends(recipe.mipFile);
        int levels=tail==null?info.mips:tail.mips;
        var data=new byte[checked(info.size+(tail==null?0:tail.size))];
        ReadBlock(recipe.file,info,data,0);
        if(tail!=null)ReadBlock(recipe.mipFile,tail,data,info.size);
        if(info.cube)return LoadCube(info,data);
        var t=new Texture2D(info.width,info.height,(TextureFormat)info.format,levels,info.linear){name=info.name};
        try{
            t.filterMode=levels>1?FilterMode.Trilinear:FilterMode.Bilinear;
            t.anisoLevel=levels>1?8:1;
            t.LoadRawTextureData(data);t.Apply(false,true);
            return t;
        }catch{Dispose(t);throw;}
    }
    static Texture LoadCube(Image info,byte[] bytes){
        var cube=new Cubemap(info.width,(TextureFormat)info.format,info.mips>1){name=info.name};
        try{
            int offset=0;
            if(cube.mipmapCount!=info.mips)throw new InvalidDataException(info.name);
            for(int face=0;face<6;face++){
                for(int mip=0;mip<info.mips;mip++){
                    int blocks=(Math.Max(1,info.width>>mip)+3)/4;
                    cube.SetPixelData(bytes,mip,(CubemapFace)face,offset);
                    offset+=blocks*blocks*(info.format==10?8:16);
                }
            }
            if(offset!=bytes.Length)throw new InvalidDataException(info.name);
            cube.Apply(false,true);
            return cube;
        }catch{Dispose(cube);throw;}
    }
    public static Material ImportMaterial(string json,Func<string,Material> template,Func<string,Texture> texture){
        var recipe=JsonUtility.FromJson<MaterialRecipe>(json);
        var s=recipe.surface;
        var p=string.IsNullOrEmpty(recipe.profile?.shader)?null:recipe.profile;
        var shader=template(recipe.template).shader;
        if(!shader || (p!=null && p.shader!=shader.name))throw new InvalidDataException(recipe.template);
        bool blend=s.transparent || (s.queue>=3000 && s.color[3]<.997f);
        var m=new Material(shader){name=s.name};
        try{
            bool lit=m.shader.name=="Universal Render Pipeline/Lit";
            void F(string k,float v){if(m.HasProperty(k))m.SetFloat(k,v);}
            void Map(string k,string id,float[] uv=null){
                if(string.IsNullOrEmpty(id)||!m.HasProperty(k))return;
                var map=texture(Array.Find(recipe.bindings,b=>b.id==id).file);
                m.SetTexture(k,map);
                if(uv==null || uv.Length!=4 || map is Cubemap)return;
                m.SetTextureScale(k,new Vector2(uv[0],uv[1]));
                m.SetTextureOffset(k,new Vector2(uv[2],uv[3]));
            }
            if(p!=null && p.shader==m.shader.name){
                foreach(var v in p.numbers)F(v.key,v.value);
                foreach(var v in p.colors){
                    var c=v.value;
                    if(m.HasProperty(v.key))m.SetVector(v.key,new Vector4(c[0],c[1],c[2],c[3]));
                }
                foreach(var t in p.maps)Map(t.key,t.id,t.uv);
                if(p.keywords!=null)foreach(var k in p.keywords)m.EnableKeyword(k);
                if(p.disabled!=null)foreach(var k in p.disabled)m.SetShaderPassEnabled(k,false);
                m.renderQueue=p.queue;
            }else{
                Map(lit?"_BaseMap":"_MainTex",s.baseTex,s.uv);
                m.SetColor(lit?"_BaseColor":"_Color",new Color(s.color[0],s.color[1],s.color[2],s.color[3]));
                Map("_BumpMap",s.bump);Map("_MetallicGlossMap",s.metal);
                Map("_AlphaMask",s.alpha);Map("_EmissionMap",s.emit);
                F("_Cutoff",blend ? .002f:s.cut);F("_Metallic",s.metallic);F("_Smoothness",s.gloss);
                F("_UseShadow",1);F("_UseReflection",s.gloss>0||s.metallic>0?1:0);
                F("_UseBumpMap",string.IsNullOrEmpty(s.bump)?0:1);
                F("_AlphaMaskMode",string.IsNullOrEmpty(s.alpha)?0:s.maskMode);
                if(s.emission!=null && s.emission.Length==4){
                    var c=new Color(s.emission[0],s.emission[1],s.emission[2],s.emission[3]);
                    if(m.HasProperty("_EmissionColor"))m.SetColor("_EmissionColor",c);
                    F("_UseEmission",c.maxColorComponent>0?1:0);
                }
                if(s.queue>=0)m.renderQueue=s.queue;
            }
            if(lit){
                if(m.GetTexture("_BumpMap"))m.EnableKeyword("_NORMALMAP");
                if(m.GetTexture("_MetallicGlossMap"))m.EnableKeyword("_METALLICSPECGLOSSMAP");
                if(m.GetFloat("_AlphaClip")>.5f)m.EnableKeyword("_ALPHATEST_ON");
                if(m.GetFloat("_Surface")>.5f)m.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
                if(m.GetColor("_EmissionColor").maxColorComponent>0)m.EnableKeyword("_EMISSION");
            }
            m.SetOverrideTag("GearLabCloth",recipe.cloth?"1":"0");
            if(m.HasProperty("_OutlineWidth"))
                m.SetFloat("_OutlineWidth",GearLabLook.Width(m.GetFloat("_OutlineWidth")));
            return m;
        }catch{Dispose(m);throw;}
    }
}
#endif
