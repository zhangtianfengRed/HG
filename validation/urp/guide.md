# 统一渲染与自动材质适配

主工程位于 D:/rev/projects/secret-flasher-manaka/recreation/Recovered，使用 Unity 2022.3.62f3。打开 Assets/GearLab.unity，在「本体适配」选择 LoveHotel、Roxanne 或催眠试穿。三个来源共用一个渲染器，保留各自的材质参数、服装分类和换色关系。当前记录的是静态迁移结果，尚未运行 Unity。

## 后续导入资源的自动材质适配

在 Unity 中将模型、原始 .mat、贴图和配套 .meta 一起放入下列目录。保留原文件夹相对关系，在目录外留好原件。自动适配会就地保存可识别的独立材质，后续新导入的原件不在本次迁移备份内。

| 放入位置 | 自动处理 |
|---|---|
| Assets/ManakaImports/Characters/来源名/ | 角色、衣物、头发、鞋、装饰、随身道具。Standard、Standard (Specular setup)、URP/Lit 和可识别的 UnityChanToonShader 转到 lilToon |
| Assets/Resources/GearImports/ 或 Assets/GearImports/ | 与 Characters 同规则，兼容原有目录 |
| Assets/ManakaImports/World/来源名/ | 场景模型和环境材质。两种 Standard 转 URP/Lit，已有 URP 材质保留 |
| Assets/StreamingAssets/来源名/ | 运行时试穿数据走下节的 SourceWardrobe 流程，不触发 .mat 转换 |

入口为 [ManakaMaterialImporter.cs](../recreation/Recovered/Assets/Editor/ManakaMaterialImporter.cs)。模型走 OnPostprocessMaterial 回调。独立 .mat 在导入或移入后排队处理，保存前跳过只读资产和材质变体。重复检查跳过已达目标的材质。外部共享材质、其他目录、用户自定义特效、现成 lilToon、UI、粒子和缺失 Shader 不自动覆盖。若模型使用外部材质，请把该材质连同依赖放在托管目录并重新关联。首次导入时若目标 Shader 尚未生成，等 Unity 完成导入后，使用 Tools → Manaka → 重新检查托管目录材质 扫描独立 .mat。内嵌材质需在模型上选择 Reimport。

转换会保留可识别的底色、主贴图和 UV 缩放偏移、法线及强度、金属度、光滑度、自发光、剔除和显式队列。根据原渲染模式选择不透明、裁剪或混合透明分支，处理裁剪阈值及部分 UTS 遮罩。半透明使用 lilToon 预乘混合，避免沿用不透明材质的目标混合因子。高光工作流和多 Pass 特效没有逐项等价关系。独立材质的转换不负责自动补图、合并网格、绑定骨骼、修穿模、制作动作或登记试穿物品。模型导入时未产生材质回调的项目也需要检查材质槽。

## 运行时试穿与新增来源

[SourceWardrobeUrp.cs](../recreation/Recovered/Assets/Restored/SourceWardrobeUrp.cs) 在当前管线为 URP 时接管 Mat。加载顺序为基础 catalog、可用的 Shop、Appearance、Urp 和按需加载的 Native。配色变体按部件和槽位重新索引材质。纹理按需解压，在卸下时按仍在使用的材质引用清理。反光滑条按原光滑度缩放，原值按钮恢复比例 1。

| 来源 | 已建配置 | 已关联贴图槽 | 新增纹理记录 | 原始证据 |
|---|---:|---:|---:|---|
| LoveHotel | 76 | 433 | 1 | [原始参数](../../lovehotel/evidence/original.json) |
| HypnoWorker | 1,327 | 8,577 | 199 | [原始参数](HypnoWorker/materials.json) 和 [Shader 表](HypnoWorker/shaders.json) |
| Roxanne | 424 | 2,084 | 17 | [原始参数](../validation/wardrobe-fit/review/Roxanne-original.json) |

- LoveHotel 原 75 份 lilToon 分支与 1 份 URP/Lit 均按原名称分配，包括透明、描边、毛绒、覆盖和假阴影。原包在 D:/BaiduNetdiskDownload/B1632/B1632.DN/B1632/PC/lovehotel/lovehotel_Data。sharedassets2.assets 的 492 号 cubemap_selecor 原先只有一面，现将六面 BC6H 和 10 级 mip 补入 Urp/extra.rxb，供两个反射槽使用。
- HypnoWorker 使用 887 份基础、437 份带 hw: 前缀的商店和 3 份 Native 配置，含 1,316 份 lilToon 与 11 份 URP/Lit。参数包来自 F:/B2010.DN/B2010/PC/HypnoWorker V1.4/HypnoWorker_Data。额外纹理位置见 [extra.csv](../validation/urp/extra.csv)。原包 17636、17639、17641 三张 Crunch 压缩立方图无法用现有解码器可靠读取，涉及 [80 个反射槽](../validation/urp/reflection-fallback.csv)。这些材质关闭 ReflectionCubeOverride，保留环境反射路径。
- Roxanne 原包在 F:/Roxanne0.9.1Itch/Roxanne/Roxanne_Data。372 份沿用 lilToon 分支，39 份 Standard 和 10 份 Unlit/Texture 映射到 lilToon，后者使用 AsUnlit。Hanafuda、MU_FX_MILK 和 MU_FX_TEARS 三份特殊效果仅保留可映射部分，原噪声动画和折射效果待核对。

后续添加运行时来源时执行以下步骤。

1. 按 [玩家装备与动作解锁](../玩家装备与动作解锁.md) 查玩家、每位可选角色、商店、解锁、任务、隐藏款、配色和使用动作。先登记原包路径、材质 ID、部件槽序和依赖。保留原始 ID，跨库重复时给 ID 和引用统一加前缀。
2. 沿用 catalog.json、textures.rxb 和 Appearance 等原有基础数据，按来源生成 Urp/materials.json，参考 [other.py](../validation/urp/other.py) 和 [profiles.py](../validation/urp/profiles.py)。这些脚本绑定本批来源和改动清单，新增来源须单独配置输入路径及写入目标。单放游戏安装包不会触发解析。
3. JSON 顶层包含 profiles 和 textures 数组。每条配置含 id、shader、queue、numbers、colors、maps，可附 keywords 和 disabled。标量为 key 与 value，颜色及向量的 value 为四个数，贴图记录 key、id 和 uv，顺序为缩放 X/Y、偏移 X/Y。保持原贴图的 sRGB、线性、mip、格式及遮罩语义。新增贴图 ID 用 extra: 前缀，写入同目录 extra.rxb，按记录的 offset、length 和 size 读取原始 Deflate 数据。立方图需标记 cube 并按六个面、每面从大到小的 mip 顺序保存。
4. 原有 19 种 Shader 引用模板位于 Assets/Resources/ManakaToon。若新增分支，按 Shader 名把斜杠和空格替换成下划线生成同名 .mat 引用。普通材质缺少逐项配置时才走通用 Surface 映射，缺失目标 Shader 时会警告并尝试 URP/Lit。新来源仍要在 GearLab 注册并清点换色、商店、Native 和动态动作引用。
5. 更新对应来源 evidence/manifest.csv、服装来源索引和 STATUS。验收前按材质 ID 对照原始槽位，区分真缺图、原本无图、可用的其他库引用和专用效果。静态测试覆盖引用和数据结构，不能确认屏幕效果。

## 工程设置与回退

[ManakaURP.asset](../recreation/Recovered/Assets/ManakaRendering/ManakaURP.asset) 同时绑定 GraphicsSettings 和 6 档 QualitySettings。使用 Unity 自带 URP 14.0.12，保留原工程 Gamma 色彩空间，开启线性光强、色温、HDR、深度与不透明纹理，关闭 MSAA。工程沿用 D:/unity 的本机依赖路径。lilToon 2.4.1 使用 [官方源码](https://github.com/lilxyzw/lilToon/tree/2.4.1) 的 Assets/lilToon，内嵌在 Packages/jp.lilxyzw.liltoon，保留 MIT 许可。D:/rev/downloads/lilToon-source-2.4.1.zip 的 SHA256 为 0F263898C6F6BA11180E07D6339ED64ADFA80B67B9D438345D29CAF824DA653E。

首次打开时由 lilStartup 根据工程管线自动从 BRP 模板生成 URP Shader。检查 Console 中的 lilToon 管线切换及导入错误。Standalone 加入 LILTOON_DISABLE_OPTIMIZATION，避免包的场景扫描漏掉运行时 JSON 中的材质功能。Unity 自身的构建变体裁剪仍需实测。

[ManakaRenderer.asset](../recreation/Recovered/Assets/ManakaRendering/ManakaRenderer.asset) 的 ManakaLook 在后处理之前执行深度和法线边缘检测、对比度、饱和度与暗角。使用 Inspector 的 Outline、Width、Contrast、Saturation 和 Vignette 调整。跳过叠加相机、游戏离屏相机及仅渲染 UI 层的相机。镜面改接 URP 相机事件。参数为本工程初值，HypnoWorker 的 WorldLook、WorldOutline、WorldGrade 仅用作参考，原算法、旧后处理栈与所有相机效果均未逐项复原。

[工程材质迁移表](../validation/urp/materials.csv) 有 833 行，405 份改用正式 lilToon，319 份转 URP/Lit，109 份保持原引用。保留项包含 20 份分区染色材质，已将共用 HS2Fabric Shader 改为 URP 前向通道，原 HS2 工具维持停用。仍有 12 份原本没有 Shader 且缺少主贴图参数的材质，无法自动推断。未改动主角色网格、骨骼、蒙皮、预制体、动作与场景文件。

[静态检查记录](../validation/urp/static.txt) 和 [校验脚本](../validation/urp/verify.py) 对应首次 Unity 打开前的快照。使用已安装 UnityPy、PyYAML、tree-sitter 和 C# 语法包的 Python 3.11 或以上版本，从主项目目录执行以下命令。

~~~powershell
$env:PYTHONPATH='D:/rev/tools/python-unity'
$py=(Get-ChildItem $HOME/.cache/codex-runtimes/*/dependencies/python/python.exe | Select-Object -First 1).FullName
& $py -B -X utf8 validation/urp/verify.py
& $py -B -X utf8 validation/urp/rollback.py
~~~

rollback.py 默认只做预检。关闭 Unity 后仅当完整快照仍匹配且确需还原时，给回退命令追加 --apply。原文件在 validation/urp/before，附属索引备份在 indexes。脚本会另存迁移版本，再还原旧文件并移出新增文件。首次打开后 Unity 可能重写 Shader、包锁或材质，此时脚本会拒绝覆盖，应按 changes.json 和 index-changes.json 逐项对比。文档保留为历史记录。

实机验收时在同一机位切换 LoveHotel 常服、透明覆盖、发饰和配色，检查卸下重穿、移动、轮廓及反光滑条。再查催眠试穿商店和 Roxanne 专用效果。在主场景复核镜面、透明排序、UI、粒子与阴影。没有启动、编译或运行 Unity，本轮不作视觉通过结论。
