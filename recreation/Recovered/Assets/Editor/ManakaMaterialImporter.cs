using System;
using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

// Only new imports in these roots opt into conversion. Never mutate shared external materials.
public sealed class ManakaMaterialImporter : AssetPostprocessor
{
    const string World = "Assets/ManakaImports/World/";
    static readonly string[] Roots = {
        World, "Assets/ManakaImports/Characters/", "Assets/Resources/GearImports/", "Assets/GearImports/"
    };
    static readonly HashSet<string> Pending = new HashSet<string>();
    static bool Managed(string path) => Roots.Any(r => path.StartsWith(r,StringComparison.OrdinalIgnoreCase));
    static bool IsWorld(string path) => path.StartsWith(World,StringComparison.OrdinalIgnoreCase);

    void OnPreprocessTexture()
    {
        if(!Managed(assetPath) || !(assetImporter is TextureImporter ti))return;
        if(ti.textureShape!=TextureImporterShape.Texture2D || (ti.textureType!=TextureImporterType.Default &&
           ti.textureType!=TextureImporterType.NormalMap))return;
        if(ti.filterMode==FilterMode.Point || assetPath.IndexOf("/UI/",StringComparison.OrdinalIgnoreCase)>=0 ||
           assetPath.IndexOf("/LUT/",StringComparison.OrdinalIgnoreCase)>=0 || assetPath.IndexOf("/Data/",StringComparison.OrdinalIgnoreCase)>=0)return;
        ti.mipmapEnabled=true;
        ti.filterMode=FilterMode.Trilinear;
        ti.anisoLevel=Mathf.Max(ti.anisoLevel,8);
    }

    void OnPostprocessMaterial(Material material)
    {
        if(Managed(assetPath)) ConvertMaterial(material,IsWorld(assetPath));
    }

    static void OnPostprocessAllAssets(string[] imported,string[] deleted,string[] moved,string[] oldPaths)
    {
        foreach(var path in imported.Concat(moved))
            if(Managed(path) && path.EndsWith(".mat",StringComparison.OrdinalIgnoreCase)) Pending.Add(path);
        if(Pending.Count==0)return;
        EditorApplication.delayCall-=Flush;
        EditorApplication.delayCall+=Flush;
    }

    [MenuItem("Tools/Manaka/重新检查托管目录材质")]
    static void Scan()
    {
        foreach(var root in Roots){
            string dir=root.TrimEnd('/');
            if(!AssetDatabase.IsValidFolder(dir))continue;
            foreach(string id in AssetDatabase.FindAssets("t:Material",new[]{dir})){
                string path=AssetDatabase.GUIDToAssetPath(id);
                if(path.EndsWith(".mat",StringComparison.OrdinalIgnoreCase))Pending.Add(path);
            }
        }
        Flush();
    }

    static void Flush()
    {
        var paths=Pending.ToArray();
        Pending.Clear();
        foreach(string path in paths){
            var m=AssetDatabase.LoadAssetAtPath<Material>(path);
            if(!m || m.isVariant || !AssetDatabase.IsOpenForEdit(path))continue;
            if(!ConvertMaterial(m,IsWorld(path)))continue;
            EditorUtility.SetDirty(m);
            AssetDatabase.SaveAssetIfDirty(m);
        }
    }

    static bool ConvertMaterial(Material m,bool world)
    {
        if(!m || !m.shader)return false;
        string source=m.shader.name;
        bool lit=source=="Universal Render Pipeline/Lit";
        bool uts=source.StartsWith("UnityChanToonShader/",StringComparison.Ordinal);
        bool standard=source=="Standard" || source=="Standard (Specular setup)";
        if(source=="Hidden/InternalErrorShader"){
            Debug.LogWarning("缺失 Shader，保留原材质并检查源包依赖 "+m.name,m);
            return false;
        }
        if(world ? !standard : (!lit && !uts && !standard))return false;
        float Read(string key,float fallback=0) => m.HasProperty(key)?m.GetFloat(key):fallback;
        Color Tint(string key,Color fallback) => m.HasProperty(key)?m.GetColor(key):fallback;
        Texture Map(string key) => m.HasProperty(key)?m.GetTexture(key):null;
        string main=lit?"_BaseMap":"_MainTex";
        if(!m.HasProperty(main))return false;
        var albedo=Map(main);
        var scale=m.GetTextureScale(main);
        var offset=m.GetTextureOffset(main);
        var tint=Tint(uts||lit?"_BaseColor":"_Color",Tint("_Color",Color.white));
        var shadow=Tint("_1st_ShadeColor",new Color(.8f,.8f,.8f,1));
        var normal=Map(uts?"_NormalMap":"_BumpMap");
        var clipMap=Map("_ClippingMask");
        bool clipMask=clipMap && Read("_IsBaseMapAlphaAsClippingMask")==0;
        bool inverse=Read("_Inverse_Clipping")>0;
        var emission=Map(uts?"_Emissive_Tex":"_EmissionMap");
        var glow=Tint(uts?"_Emissive_Color":"_EmissionColor",Color.black);
        bool spec=source=="Standard (Specular setup)";
        var metalMap=Map(spec?"_SpecGlossMap":"_MetallicGlossMap");
        float gloss=Read(lit?"_Smoothness":metalMap?"_GlossMapScale":"_Glossiness",.25f);
        float metal=Read("_Metallic"), bump=Read("_BumpScale",1), cull=Read(uts?"_CullMode":"_Cull",2);
        float cutoff=Read(uts?"_Clipping_Level":"_Cutoff",.5f);
        int mode=uts?(source.Contains("TransClipping")?2:source.Contains("Clipping")?1:0):
            lit?(Read("_Surface")>0?2:Read("_AlphaClip")>0?1:0):(int)Read("_Mode");
        int queue=m.renderQueue==m.shader.renderQueue ? -1 : m.renderQueue;
        bool blend=mode>=2;
        string suffix=(blend?"Transparent":mode==1?"Cutout":"")+(uts&&!source.Contains("NoOutline")?"Outline":"");
        string target=world?"Universal Render Pipeline/Lit":suffix.Length==0?"lilToon":"Hidden/lilToon"+suffix;
        var shader=Shader.Find(target);
        if(!shader || !shader.isSupported || shader.FindPropertyIndex(world?"_BaseMap":"_MainTex")<0){
            Debug.LogWarning("目标 Shader 尚未就绪，保留原材质 "+m.name+" → "+target,m);
            return false;
        }
        m.shader=shader;
        m.shaderKeywords=Array.Empty<string>();
        void Set(string k,float value){if(m.HasProperty(k))m.SetFloat(k,value);}
        string key=world?"_BaseMap":"_MainTex";
        m.SetTexture(key,albedo);m.SetTextureScale(key,scale);m.SetTextureOffset(key,offset);
        m.SetColor(world?"_BaseColor":"_Color",tint);
        m.SetTexture("_BumpMap",normal);Set("_BumpScale",bump);
        Set("_Smoothness",gloss);Set("_Metallic",metal);Set("_Cull",cull);
        Set("_Cutoff",blend&&!uts ? .001f:Mathf.Max(.001f,cutoff));
        m.SetColor("_EmissionColor",glow);m.SetTexture("_EmissionMap",emission);
        m.SetOverrideTag("RenderType",blend?"Transparent":mode==1?"TransparentCutout":"Opaque");
        if(world){
            Set("_WorkflowMode",spec?0:1);Set("_Surface",blend?1:0);
            Set("_AlphaClip",mode==1?1:0);Set("_Blend",mode==3?1:0);
            Set("_BlendModePreserveSpecular",mode==3?1:0);
            Set("_SrcBlend",mode==2?5:1);Set("_DstBlend",blend?10:0);Set("_ZWrite",blend?0:1);
            Set("_SrcBlendAlpha",1);Set("_DstBlendAlpha",blend?10:0);
            if(normal)m.EnableKeyword("_NORMALMAP");
            if(metalMap)m.EnableKeyword("_METALLICSPECGLOSSMAP");
            if(spec)m.EnableKeyword("_SPECULAR_SETUP");
            if(blend)m.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
            if(mode==3)m.EnableKeyword("_ALPHAPREMULTIPLY_ON");
            if(mode==1)m.EnableKeyword("_ALPHATEST_ON");
            if(glow.maxColorComponent>0)m.EnableKeyword("_EMISSION");
            if(Map("_OcclusionMap"))m.EnableKeyword("_OCCLUSIONMAP");
        }else{
            Set("_TransparentMode",blend?2:mode);
            Set("_SrcBlend",1);Set("_DstBlend",blend?10:0);
            Set("_SrcBlendAlpha",1);Set("_DstBlendAlpha",blend?10:0);
            Set("_AlphaToMask",mode==1?1:0);Set("_ZWrite",blend&&!uts?0:1);
            Set("_UseBumpMap",normal?1:0);Set("_UseShadow",1);
            Set("_UseReflection",metal>0||metalMap||gloss>0?1:0);
            Set("_UseEmission",glow.maxColorComponent>0?1:0);
            if(uts)m.SetColor("_ShadowColor",shadow);
            if(clipMask){
                m.SetTexture("_AlphaMask",clipMap);Set("_AlphaMaskMode",1);
                Set("_AlphaMaskScale",inverse?-1:1);Set("_AlphaMaskValue",inverse?1:0);
            }
        }
        m.renderQueue=queue>=0?queue:blend?3000:mode==1?2450:-1;
        return true;
    }
}
