from edit import *
guide=M/'渲染/统一渲染与自动材质适配.md'
guide.write_text(text(work/'guide.md'),'utf-8')
def insert(p,desc):
 s=text(p)
 if desc in s:return
 first,rest=s.split('\n',1)
 p.write_text(first+'\n\n'+desc+'\n\n'+rest.lstrip(),'utf8')
info='[统一渲染与自动材质适配](渲染/统一渲染与自动材质适配.md)'
insert(M/'STATUS.md',f"""### 主工程 URP 与统一试穿渲染

Unity 2022.3.62f3 主工程已配置 URP 14.0.12、嵌入式 lilToon 2.4.1 和 ManakaLook。入口 Assets/GearLab.unity → 本体适配，LoveHotel、催眠试穿、Roxanne 共用新的运行时材质入口。后续新增材料先读 {info}，含托管目录、运行时配置生成、依赖、缺图排查与回退。文末保留旧阶段记录，涉及旧管线的结论以本节为准。

[静态检查](validation/urp/static.txt) 通过 6 个画质档、833 份既有材质清点、1,827 条运行时配置、11,094 条贴图槽引用和 217 条补充纹理记录。LoveHotel 76/76，其中 75 份 lilToon、1 份 URP/Lit，另补完整六面反射图。既有 check_links.py 核验 7,327 行。原角色网格、骨骼和动作未改。按要求仅静态检查，未编译、未启动 Unity。

缺口包括催眠试穿 3 张压缩立方图对应的 80 个环境反射回退、Roxanne 3 份近似特效和工程原本 12 份空 Shader。首次打开时还需确认 lilToon 生成 URP 版本、透明混合、镜面、相机和 UI。下一步静态命令为 python -B -X utf8 validation/urp/verify.py，解释器及依赖见上述文档。""")
insert(M/'服装来源索引.md',f"""### 新增资源必读

{info} 汇总各来源材质、Shader、贴图补包、转换目录和验证命令。角色与服装走 Assets/ManakaImports/Characters，场景走 Assets/ManakaImports/World，动态试穿按来源生成 Urp/materials.json。LoveHotel、HypnoWorker、Roxanne 均已接入。""")
for n,line in [('LoveHotel','76 份材质、433 条贴图关联，补齐 cubemap_selecor 六个面。'),('Roxanne','424 份材质、2,084 条贴图关联，3 份专用效果采用近似映射。'),('HypnoWorker','1,327 份材质含 437 份商店配置，80 个反射槽使用环境反射回退。')]:
 insert(M/(n+'接入说明.md'),f'渲染更新见 {info}。{line}以下旧版材质描述仅作历史对照，未做 Unity 实机验收。')
insert(M/'渲染/HypnoWorker/README.md','后续主工程已切换管线，详见 [统一渲染与自动材质适配](../统一渲染与自动材质适配.md)。下文保留切换前的调查基线。')
for p in [guide,M/'STATUS.md',M/'服装来源索引.md',M/'LoveHotel接入说明.md']:
 for link in re.findall(r'\]\(([^)]+)\)',text(p)):
  if not link.startswith(('http','#')) and not (p.parent/link.split('#')[0]).exists():print('missing link',p.name,link)
print('docs',guide.stat().st_size)

