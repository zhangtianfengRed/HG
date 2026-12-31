# HypnoWorker 渲染参考与统一方案

后续主工程已切换管线，详见 [统一渲染与自动材质适配](../统一渲染与自动材质适配.md)。下文保留切换前的调查基线。

先打开 [离线材质浏览器](材质浏览器.html)。默认检索 Milltina_Body，重置后可按角色、部件、材质、贴图、Shader 和接入状态筛选。数据内嵌，使用支持 DecompressionStream 的浏览器。角色筛选基于原始预制体槽位，换色时替换的引用另查配色表。工具显示原始参数，不渲染模型。

## 结论与优先顺序

目标是让同样的布料、皮肤和头发在角色、试穿和主场景中保持相同的材质响应。统一的是材质分类、灯光条件和调色基准。透明覆盖、皮肤、毛发和金属各自保留必要的 Shader 分支。当前阶段完成只读盘点、关联与差异检查。运行工程和项目设置未切换。

1. 先补齐 Shop 的 437 份 lilToon 映射。现有 Appearance/profiles.json 有 879 项，包含 Emma 身体、面部和透明覆盖。Shop 的 437 个原始材质 ID 全部在这批配置之外，运行时还加了 hw: 前缀。只去掉前缀无法补齐缺项。应复用原参数解析规则生成独立映射，另补遮罩与附加贴图，保留槽序、UV、队列、剔除、深度写入、透明方式和配色引用。
2. 先在 GearLab 做可切换对照。固定一盏主光、相机和曝光，分别验皮肤、脸、发型、棉布、亮皮、透明袜和金属。关闭后处理检查轮廓及高光，再逐项恢复色调和 Bloom。对照变化应限于外观，保持角色网格、蒙皮、骨骼、动作、物理和原始资源文件不变。
3. 为其他来源建立相同的材质字段表，保留原始值及映射记录。未知槽位按材质 ID 列入缺口。先让服装、道具和新导入素材走相同解析入口，再接 Manaka 本体。原立绘和屏幕 UI 避免重复曝光、描边。
4. 场景独立管理室内选装与室外日景。决定迁移 URP 前核对所有场景、摄像机层、粒子、阴影、透明、多 Pass 和现有自定义 Shader。保留当前内置管线作为回退。未来如果要求一致的 URP 渲染器特性，需要单独实现及对照验证。

## 可核实的原包关系

来源 F:/B2010.DN/B2010/PC/HypnoWorker V1.4/HypnoWorker_Data，Unity 6000.3.11f1。目标 Manaka Unity 2022.3.62f3，GraphicsSettings 和 QualitySettings 的管线引用为空，ProjectSettings 的 m_ActiveColorSpace 为 0。原包 GraphicsSettings 和 PC 质量均引用 globalgamemanagers.assets:2250，名称 PC_RPAsset。原包线性光强与色温标志为真，尚未可靠读出 PlayerSettings 的色彩空间，不能从光强标志推断。

| 证据 | 静态结果 | 使用边界 |
|---|---|---|
| [管线引用](管线引用.csv) | PC_Renderer 2251 引用 SSAO 2275，WorldRenderer 2254 引用 WorldLook 2237、WorldOutline 2259、WorldGrade 2263 | 两个全屏特性序列化首字段均为 0，WorldLook 为 1。实际相机选择和运行时开关待确认 |
| [组件原始数据](components.json) | DefaultVolumeProfile 引用 WorldToonLook 2225，WorldOutline 与 WorldGrade 材质分别指向 Hitotoki/World/Outline 和 Hitotoki/World/Grade | 保留偏移、对象 ID 和原始数据，尚未还原自定义着色算法 |
| [场景数据](scene.json) | level2 场景相机 FOV 62，HDR 开，MSAA 关。1 个方向光、9 个点光、6 个反射探针，雾密度 0.016 | 静态序列化值。灯光层级、局部姿态和探针参数均在 JSON 内 |
| [后处理](后处理参数.csv) | level2:26568 引用 Day_Global Volume Profile。HomeSelectLook 另存于 sharedassets0.assets:254 | 未证明截图帧一定启用 HomeSelectLook。字段按布局推定，override 关闭的值不应强制套用 |
| [着色器](Shader清单.csv) | 145 个 Shader 对象，17 个 lilToon 系列。5,090 个材质中 4,027 个引用 lilToon | 保留名称、Pass、属性、编译平台与哈希。未获得可编辑的原始 Shader 源码，4 个材质使用外部内置着色器 |

HomeSelectLook 可作为室内对照起点。按序列化布局推定，对比度 10、饱和度 6、曝光 0、Bloom 阈值 1、强度 0.8、散射 0.72、暗角强度 0.30、平滑 0.42。日景配置的曝光 0.64、对比度 6.2、饱和度 13.3。两个配置分别验证，避免叠加。完整组件列表见 [Volume 关系](volume-profiles.json)。

## 如何查一件衣服

1. 按 [角色部件](角色部件.csv) 的角色、部件和槽位找到材质 ID。覆盖 21 个角色的 6,107 个槽位记录。[全场景与资源槽位](renderer-slots.csv) 共 17,852 条。初始启用状态不能代替购买和换装逻辑。
2. [材质索引](材质索引.csv) 查 Shader 和功能开关。[原材质](materials.json) 含浮点、颜色和向量、关键字、纹理绑定、UV、队列等，键为序列化文件名加对象 ID。务必连文件名一起比对。[配色引用](配色引用.csv) 存储原始路径序列。
3. [贴图关联](贴图关联.csv) 共 29,428 个绑定槽，涉及 2,679 个静态纹理对象和 1 个 RenderTexture。SmartPhone_Another_Screen 的 _Main2ndTex 是运行时渲染目标 resources.assets:17604，不能当作缺失贴图。引用、流文件和偏移用于回查，未重复复制全部纹理。
4. [Shader 属性](shaders.json) 查原始属性默认值与 Pass 列表。运行时对应代码见 [SourceWardrobe](../../recreation/Recovered/Assets/Restored/SourceWardrobe.cs)、[外观配置读取](../../recreation/Recovered/Assets/Restored/SourceWardrobeAppearance.cs) 和 [WardrobeToon](../../recreation/Recovered/Assets/Resources/WardrobeToon.shader)。浏览器的 WardrobeToon 标注表示存在配置，着色器不可用时仍会回退。

### Emma 参考材质

| 原材质 ID | 用途 | 原始 Shader 与差别 |
|---|---|---|
| resources.assets:3873 | Milltina_Body | Hidden/lilToonCutoutOutline，阴影、MatCap、反射、边缘光和宽度遮罩 |
| resources.assets:3876 | Milltina_Face | Hidden/lilToonOutline，阴影、MatCap 与描边，反射和边缘光关闭 |
| resources.assets:3877 | Milltina_Face_Alpha | Hidden/lilToonTransparent，保留透明层与遮罩，不套身体反射及描边 |

上述数值来自发布包，未验证运行时的材质属性覆盖、动态光源和后处理混合。未编译、未启动 Unity。重新盘点在 D:/rev/projects/hypnoworker 按原有 Python 环境依次运行 python -B analysis/render_inventory.py、python -B analysis/render_index.py、python -B analysis/render_view.py。原材料来源文件见 [files.csv](files.csv)，生成过程的读取异常见 [issues.csv](issues.csv)。
