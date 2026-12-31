using UnityEngine;
using UnityEditor;
using System;
using System.IO;
using System.Linq;
using System.Diagnostics;

public class HS2Importer : EditorWindow {
    [Serializable] public class Entry { public string key,label,group; }
    [Serializable] public class Catalog {public Entry[] items; public string[] errors;}
    string file="",message="",title="",filter="";
    Catalog catalog;
    int selected,template;
    Vector3 rotation,scale=Vector3.one,shift;
    float gap=.002f,reach=.035f;
    bool shapes=true,cutout,gloveShell;
    Vector2 scroll;
    static string Project=>Path.GetFullPath(Path.Combine(Application.dataPath,"../../.."));
    static string Python=>Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.UserProfile),".cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe");
    static string Extractor=>Path.Combine(Project,"analysis/hs2_extract.py");
    [MenuItem("Tools/Selestia/HS2 服装转换")]
    public static void ShowTool()=>GetWindow<HS2Importer>("HS2 → Selestia");
    static string Run(string src,string dest,string id=""){
        if(!File.Exists(Python)||!File.Exists(Extractor)) throw new Exception("未找到本机 Python 或 analysis/hs2_extract.py");
        var config=new ProcessStartInfo(Python,"-B \""+Extractor+"\" \""+src+"\" \""+dest+"\" "+id){
            UseShellExecute=false,CreateNoWindow=true,RedirectStandardError=true,RedirectStandardOutput=true};
        config.EnvironmentVariables["PYTHONUTF8"]="1";
        using(var job=Process.Start(config)){
            var err=job.StandardError.ReadToEndAsync(); var output=job.StandardOutput.ReadToEndAsync();
            if(!job.WaitForExit(180000)){job.Kill();throw new TimeoutException("解析超时");}
            if(job.ExitCode!=0) throw new Exception(err.Result);
            return err.Result;
        }
    }
    void Task(string name,Action work) {
        try {EditorUtility.DisplayProgressBar("HS2 → Selestia",name,.45f);work();}
        catch(Exception e){message=e.Message;UnityEngine.Debug.LogException(e);}
        finally { EditorUtility.ClearProgressBar(); }
    }
    static string Cache()=>Path.Combine(Application.temporaryCachePath,"HS2Fit",Guid.NewGuid().ToString("N"));
    string previousKey;
    static string PartName(Entry e)=>e.label.Substring(e.label.LastIndexOf('/')+1).Trim();
    static bool Accessory(Entry e)=>Path.GetFileName(e.label.Split(new[]{"  /  "},StringSplitOptions.None)[0]).StartsWith("ao_",StringComparison.OrdinalIgnoreCase);
    static int Suggest(Entry e){
        string n=PartName(e).ToLowerInvariant();
        if(n.Contains("bra_") || n.EndsWith("_bra")) return 1;
        if(n.Contains("shorts_") || n.Contains("panty")) return 2;
        if(n.Contains("sock") || n.Contains("stocking") || n.Contains("pantyhose") || n.Contains("tights")) return 3;
        if(n.Contains("glove")) return 4;
        if(n.Contains("shoe") || n.Contains("boot")) return 5;
        return 0;
    }
    [Serializable] class Request {public string[] keys;}
    [Serializable] class Result {public string digest,error;}
    [Serializable] class Results {public Result[] items;public string[] errors;}
    static readonly string[] Types={"全身","上身贴身衣","下身贴身衣","长袜","手套","鞋"};
    bool advanced;
    static Entry[] Clothes(Catalog c)=>c.items.Where(x=>!Accessory(x)).ToArray();
    static string Kind(Entry e)=>Suggest(e)==0?"未识别":Types[Suggest(e)];
    static Catalog Scan(string path){
        var dir=Cache();Run(path,dir);
        return JsonUtility.FromJson<Catalog>(File.ReadAllText(Path.Combine(dir,"index.json")));
    }
    public static string Batch(string[] files){
        var known=new System.Collections.Generic.HashSet<string>();
        const string dest="Assets/Resources/GearImports";
        if(AssetDatabase.IsValidFolder(dest))
            foreach(var guid in AssetDatabase.FindAssets("t:Prefab",new[]{dest})){
                var prefab=AssetDatabase.LoadAssetAtPath<GameObject>(AssetDatabase.GUIDToAssetPath(guid));
                if(prefab && prefab.TryGetComponent<SelestiaOutfit>(out var saved))
                    foreach(var tag in AssetDatabase.GetLabels(prefab))known.Add(saved.packName+"|"+tag);
            }
        int made=0,duplicate=0,unknown=0,accessory=0;
        var errors=new System.Collections.Generic.List<string>();
        bool stopped=false;
        foreach(string path in files){
            if(stopped)break;
            string name=Path.GetFileName(path);
            try{
                if(!Application.isBatchMode && EditorUtility.DisplayCancelableProgressBar("扫描服装包",name,0)){stopped=true;break;}
                var cat=Scan(path);
                errors.AddRange(cat.errors);
                var clothes=Clothes(cat);
                accessory+=cat.items.Length-clothes.Length;
                var entries=clothes.Where(e=>Suggest(e)!=0).ToArray();
                unknown+=clothes.Length-entries.Length;
                if(entries.Length==0)continue;
                var dir=Cache();Directory.CreateDirectory(dir);
                File.WriteAllText(Path.Combine(dir,"request.json"),JsonUtility.ToJson(new Request{keys=entries.Select(e=>e.key).ToArray()}));
                Run(path,dir,"batch");
                var results=JsonUtility.FromJson<Results>(File.ReadAllText(Path.Combine(dir,"result.json")));
                for(int i=0;i<entries.Length;i++){
                    var e=entries[i];string label=(string.IsNullOrEmpty(e.group)?Kind(e):e.group)+" · "+PartName(e)+" ["+e.key+"]";
                    if(!Application.isBatchMode && EditorUtility.DisplayCancelableProgressBar(name,label,(float)i/entries.Length)){stopped=true;break;}
                    try{
                        var result=results.items[i];
                        if(string.IsNullOrEmpty(result.digest))throw new Exception(result.error);
                        string tag="HS2Fit_"+Suggest(e)+"_"+result.digest;
                        string pack=Path.GetFileNameWithoutExtension(path);
                        if(known.Contains(pack+"|"+tag)){duplicate++;continue;}
                        var output=SelestiaFit.Build(Path.Combine(dir,i.ToString()),label,Suggest(e),Vector3.zero,Vector3.one,Vector3.zero,.002f,true,false,packName:pack,setName:e.group,partName:PartName(e));
                        var obj=AssetDatabase.LoadAssetAtPath<GameObject>(output);
                        AssetDatabase.SetLabels(obj,new[]{tag});known.Add(pack+"|"+tag);made++;
                    }catch(Exception ex){errors.Add(name+" / "+PartName(e)+" "+ex.Message);}
                }
            }catch(Exception ex){errors.Add(name+" "+ex.Message);}
        }
        AssetDatabase.SaveAssets();
        return (stopped?"已停止，保留已完成项目。\n":"")+$"新增 {made} 件，重复 {duplicate} 件，配件 {accessory} 件，未识别 {unknown} 件，错误 {errors.Count} 条。\n进入 GearLab → 导入 试穿。未识别部件可用高级设置单独处理。\n"+string.Join("\n",errors);
    }
    void OnGUI(){
        scroll=EditorGUILayout.BeginScrollView(scroll);
        EditorGUILayout.LabelField("批量导入服装",EditorStyles.boldLabel);
        EditorGUILayout.HelpBox("选包后自动匹配尺寸，只调整服装。配件、未识别部件和已批量导入的相同内容会跳过。",MessageType.Info);
        using(new EditorGUI.DisabledScope(EditorApplication.isPlaying)){
            if(GUILayout.Button("选择服装包",GUILayout.Height(30))){
                var path=EditorUtility.OpenFilePanel("选择 zipmod、zip、unity3d 或 bundle",Project,"");
                if(!string.IsNullOrEmpty(path))Task("读取部件列表",()=>{
                    file=path;catalog=null;previousKey=null;selected=0;filter="";title="";message="";advanced=false;
                    catalog=Scan(path);message=string.Join("\n",catalog.errors);
                });
            }
            if(GUILayout.Button("一键修正全部旧导入件（仅首次）"))Task("检查服装表面",()=>message=GarmentClearance.Upgrade());
            if(GUILayout.Button("批量导入文件夹中的全部 ZIPMOD")){
                var folder=EditorUtility.OpenFolderPanel("仅导入当前文件夹中的 ZIPMOD",Project,"");
                if(!string.IsNullOrEmpty(folder))Task("批量导入",()=>{
                    var files=Directory.GetFiles(folder,"*.zipmod");
                    message=files.Length==0?"未找到 ZIPMOD":Batch(files);
                });
            }
            if(catalog!=null){
                EditorGUILayout.LabelField(Path.GetFileName(file),EditorStyles.wordWrappedLabel);
                var clothes=Clothes(catalog);
                var ready=clothes.Count(x=>Suggest(x)!=0);
                EditorGUILayout.LabelField(string.Join("    ",clothes.GroupBy(Kind).Select(g=>g.Key+" × "+g.Count())),EditorStyles.wordWrappedLabel);
                using(new EditorGUI.DisabledScope(ready==0))
                    if(GUILayout.Button($"一键导入已识别服装（去重前 {ready} 件）",GUILayout.Height(36)))Task("批量导入",()=>message=Batch(new[]{file}));
            }
            if(!string.IsNullOrEmpty(message))EditorGUILayout.HelpBox(message,MessageType.Info);
            if(catalog!=null && (advanced=EditorGUILayout.Foldout(advanced,"高级设置 · 单件手动转换",true))){
                filter=EditorGUILayout.TextField("筛选",filter);
                var list=Clothes(catalog).Where(x=>x.label.IndexOf(filter,StringComparison.OrdinalIgnoreCase)>=0).ToArray();

                if(list.Length>0){
                    selected=EditorGUILayout.Popup("部件",Mathf.Clamp(selected,0,list.Length-1),list.Select(x=>PartName(x)+" ["+x.key+"]").ToArray());
                    var choice=list[selected];
                    if(previousKey!=choice.key){ previousKey=choice.key; template=Suggest(choice); gloveShell=false; }
                    EditorGUILayout.LabelField(choice.label,EditorStyles.wordWrappedMiniLabel);
                    template=EditorGUILayout.Popup("参考尺寸",template,new[]{"全身","上身贴身衣","下身贴身衣","长袜","手套","鞋"});
                    if(template==4){
                        gloveShell=EditorGUILayout.Toggle("长手套贴身重建",gloveShell);
                        if(gloveShell) EditorGUILayout.HelpBox("用身体表面重建无贴图长手套，不保留原轮廓。只应用间隙和形变设置。",MessageType.Info);
                    }
                    title=EditorGUILayout.TextField("试穿名称（可选）",title);
                    rotation=EditorGUILayout.Vector3Field("额外旋转（度）",rotation);
                    scale=EditorGUILayout.Vector3Field("尺寸倍率 XYZ",scale);
                    shift=EditorGUILayout.Vector3Field("位置修正 XYZ（米）",shift);
                    gap=EditorGUILayout.Slider("表面间隙（米）",gap,0,.015f);
                    reach=EditorGUILayout.Slider("局部修正范围（米）",reach,.005f,.06f);
                    EditorGUILayout.HelpBox("仅调整服装。宽松款可减小修正范围。控制台 inward 为附近疑似穿入顶点数，outsideRange 为未做间隙修正的远处顶点。",MessageType.Info);
                    shapes=EditorGUILayout.Toggle("转移身体形变",shapes);
                    cutout=EditorGUILayout.Toggle("主贴图透明裁剪",cutout);
                    if(GUILayout.Button("转换并加入 GearLab",GUILayout.Height(34))) Task("生成蒙皮、材质与预制体",()=>{
                        var entry=list[selected];var dir=Cache();
                        var warning=Run(file,dir,entry.key);
                        string path=SelestiaFit.Build(dir,string.IsNullOrWhiteSpace(title)?PartName(entry)+" ["+entry.key+"]":title,template,rotation,scale,shift,gap,shapes,cutout,template==4 && gloveShell,reach,Path.GetFileNameWithoutExtension(file),entry.group,string.IsNullOrWhiteSpace(title)?PartName(entry):title);
                        Selection.activeObject=AssetDatabase.LoadAssetAtPath<GameObject>(path);
                        message="已生成 "+path+"\n打开 GearLab 运行，在导入页试穿。"+warning;
                    });
                } else GUILayout.Label("无匹配部件");
            }
        }
        EditorGUILayout.EndScrollView();
    }
    public static void TestImport(){
        var dir=Cache();
        string src=Path.Combine(Project,"validation/hs2probe/local-test.zipmod");
        Run(src,dir);
        var cat=JsonUtility.FromJson<Catalog>(File.ReadAllText(Path.Combine(dir,"index.json")));
        var e=cat.items.First(x=>x.key=="0:-4322087166626232247");
        Run(src,dir,e.key);
        string path=SelestiaFit.Build(dir,"Local stocking test",3,Vector3.zero,Vector3.one,Vector3.zero,.002f,true,false);
        var r=AssetDatabase.LoadAssetAtPath<GameObject>(path).GetComponent<SkinnedMeshRenderer>();
        var mesh=r.GetComponent<SelestiaOutfit>().garmentMesh;
        if(!r.sharedMaterials.Any(x=>x.mainTexture) || !mesh || mesh.boneWeights.Length!=mesh.vertexCount) throw new Exception("Texture or skin missing");
        GearLabBuilder.Verify();
    }
}
