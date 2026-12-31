# NTR Master V1.0.2 接入说明

## 当前复查 · 保留原设计开口

GearLab → 本体适配 → NTR Master。本轮按截图定位，先核对原网格与各配色遮罩，再修正有布料的三角面和跟随权重。只改 9 个衣物网格的相关数据。未改人物身体、骨骼、原图、材质、索引、UV、装备状态或动作。原先的 0 是对静止顶点的筛查结果，三角面中间仍可能相交。今后以 [布面复查](../ntr-master/evidence/panel-comparison.csv) 和 [保护范围](../ntr-master/evidence/panel-locks.csv) 一起判断。

| 原图对应 | 已处理 | 保留与待核 |
|---|---|---|
| Shinano 反兔女郎 GyakuBunny，ID 2009 | r19081 闭合袜脚按脚部截面调整长度、脚背与大腿跟随。r19156 局部校正鞋尖 | 袜脚原模型没有开口，鞋口有明确边缘。锁定鞋口、腰部及装饰边，保留其他原生露肤 |
| Shinano 职业装 KittyNitty，ID 2005 | r18993 上衣只处理首个布料槽，补上随胸部变化的通道。r19311 调整袜面与腿部跟随 | 不加面，不填领口，原有衣摆与细节槽保持 |
| 第三张粉色服装 | 用户确认来源为 NTR Master，截图没有显示单件名。按候选装备原始几何独立核对，修正 Shinano 运动服 r19038 / r19120、Moe 运动服 r18988 / r19142，以及巡警服袜子 r19355 已检测到的相交 | 不能仅由腰带、链条和颜色确定整套搭配。两组运动服每组共用同一套几何，不同款有不同透明裁剪。取各款和配色共同有布料的区域，未补洞、替换贴图或强制改款 |

判定依据包括 [原配置和部件](../ntr-master/evidence/shop.csv)、[原材质](../ntr-master/evidence/original.json)、各部件绑定姿势和原始贴图 Alpha。锁定原网格的开放边界及遮罩交界顶点，未以皮肤颜色筛选。统计是检测样本次数，包含不同网格和状态的重复采样。先对三角形中心与三条边中点做近似初筛，再将候选位置与身体最近三角面复核。阈值为向内超过 0.6 毫米。权重按对应身体表面插值到衣服，未改身体。

| 局部测试 | 采样次数 | 调整前疑似 | 调整后疑似 |
|---|---:|---:|---:|
| 静止 | 200,276 | 1,158 | 0 |
| 上身两种摆动 | 83,488 | 2,154 | 0 |
| 双侧迈步 | 317,064 | 4,362 | 7 |

镜像迈步余下 r19081 一次，深度约 0.61 毫米。Moe 的 r18988、r19142 在同一位置各三次，最深 1.23 毫米。涉及受保护边缘，保留原状。摆动和迈步是根据绑定姿势施加的离线测试，无法证明所有动画、叠穿、局部开关或实机显示无穿模。未运行 Unity。

[检查脚本](../ntr-master/analysis/panel_check.py) 默认比对暂存数据。原版备份在 ../ntr-master/validation/panel-before，修正版本在 panel-stage。已发布 meshes.rxb 及 Appearance 内的 follow.rxb、follow.json 和 surface.rxb。重新导出前先确认基线和缓存仍对应当前版本。不得直接在新版本套用旧编号和缓存。

GearLab → 本体适配 → NTR Master 使用 Manaka 预览副本，默认 Shinano 日常装。衣柜按 Shinano 和 Moe 筛选。两人合计 25 个套装入口，另有 218 个单件和道具入口（含玩家球棒）。不替换本体、身体网格或骨骼，不读取原游戏存档。

在主工程打开 [GearLab.unity](recreation/Recovered/Assets/GearLab.unity)。角色筛选只约束衣柜，道具和动作另列。详情可查询来源、原有条件、已关联的动作和配色。Shinano 219 项、Moe 23 项、玩家 1 项，包含 8 个发型、12 个装备道具和 1 个手持道具。整套和单件共享网格。161 个入口有 848 种配色选择，包含按槽位预览的组合，不作为独立服装计数。

## 原始来源与筛选

原包位于 F:/B2046.DN/B2046/PC/NTR Master V1.0.2，Unity Mono 2022.3.33f1c1。目标为 Unity 2022.3.62f3。[输入哈希](../ntr-master/evidence/input.csv) 和 [导入文件哈希](../ntr-master/evidence/manifest.csv) 分开记录。实际文件在 [StreamingAssets/NTRMaster](recreation/Recovered/Assets/StreamingAssets/NTRMaster)。

- sharedassets0.assets 的 GirlfriendSetting 945 与 ServantSetting 942 分别关联 Shinano 35 条和 Moe 2 条配置。level0 的 ClothControl 5598、5563 提供基础和日常衣物，连同 resources.assets 预制件追踪到渲染器。两名 PolicemanSetting 941、944 未纳入。Kevin 仅接入原玩家球棒。
- 原包 37 条衣物配置中，21 条带上架标志，10 条未上架，另有 6 条地图收集服装，分别为 DevilCop、GyakuBunny、StereoPunk、BunnyAngel、ObsidianGrace、BunnySuccubus。按实物引用开放试穿。商店标志不能证明已拥有，等级、存档进度和剧情条件尚未全部确认。 [逐项条件](../ntr-master/evidence/conditions.csv) 与 [配置到网格](../ntr-master/evidence/shop.csv) 可按 id 对照。未挂有效网格和材质的 r19111、r18949 以及禁用的占位立方体 r17861 未作为服装展示。
- [原方法位置](../ntr-master/evidence/methods.csv) 可从 Assembly-CSharp.dll 的 ClothCollectionHelper 初始化 0x49660、IsMapSuit 0x48cee、ClothItemSetting.get_CanPurchase 0x7fdc5、ShopUI.OnBuy 0x621b4 和 PlayerData.UnlockClothPartAndCheckSuit 0x3df94 复查。均为 RVA。
- [控制器](../ntr-master/evidence/controllers.json) 对应 [160 个人形片段](../ntr-master/evidence/animations.csv) 和 12 个独立表情，其中各有 6 个和 1 个静态姿势。按目标通道匹配[表情曲线](../ntr-master/evidence/face.csv)，不执行原游戏事件。另有 [7 个局部动画](../ntr-master/evidence/local.csv) 和 44 个手动形变状态。球棒 6 段在 Manaka 持握点上复用原 Weapon 旋转并校正相对手部的偏移，未复现第一人称手臂、多人交互、原任务流程或事件驱动的完整穿脱逻辑。

## 缺图或颜色错误

先在 [逐槽明细](服装资源明细.csv) 按 NTRMaster、物品和槽位筛选，或直接查[本来源明细](../ntr-master/evidence/inventory.csv)。对照 [换色覆盖](../ntr-master/evidence/skin-overrides.csv)、[原材质](../ntr-master/evidence/original.json) 和 [贴图来源](../ntr-master/evidence/textures.csv)。用源文件名及 PathID 回查 NTR Master_Data 下对应的 assets 与配套资源流。不要只按同名图片替换。

沿用 [URP、lilToon 与自定义渲染特性](渲染/统一渲染与自动材质适配.md)。539 个配置共 3,731 个贴图槽，703 条纹理含 20 张立方图。见 [原始回退槽](../ntr-master/validation/fallback-before.csv) 及 [恢复后缺图表](../ntr-master/evidence/fallback.csv)。4 个袜类网格追加原 UV1 和 UV2。[材质与美术标准](渲染/美术基准与后续接入.md) 也适用于其他来源。

## 当前修复

NTR Master 已修正 11 个网格的局部变形及腰口内部封面。139 个网格共 1,070,929 个静态点复查，原 64 个疑似点现为 0。原始 25 个反射槽已恢复。35 个特殊材质分为 23 个重建的透明渐变分支、11 个独立无光照分支、1 个按 7 个运行时 Pass 对齐的描边材质。透明公式仍需实机比对。球棒与开关道具已按原始轨道和状态速度接入预览，未移植第一人称手臂、命中、音效或完整游戏逻辑。

球棒在「道具 → 手持」装备，装备完成后跟随移动。Shift 跑步，面板选择「挥击 / 连击」切换两段攻击。「球棒随移动」恢复跟随。「启动道具 / 关闭道具」控制带有 r19118 的原联动组件。原控制器 sharedassets0.assets:843 的 Run 为 2 倍，Attack 4、6 为 1.5 倍。resources.assets:2054 和 2055 的 move 均为 0.5 倍。状态条件及过渡记录在 [item-states.json](../ntr-master/evidence/item-states.json)。移动输入按本项目走跑映射，未逐帧模拟原过渡混合。

[修改前](../ntr-master/validation/risk-before.csv) · [网格调整](../ntr-master/evidence/seams.csv) · [当前穿模复查](../ntr-master/evidence/clearance-confirm.csv)。10 个网格修正局部表面，另一个 r19164 移除穿过腰部的内部扇面及中心点，54 个三角形，并同步重排跟随、法线与形变。353 个网格共 2,016,236 个顶点。静态筛查未覆盖运动、多层重叠、形变极值或最终材质效果。

[静态结构](../ntr-master/validation/static.txt) · [材质与贴图](validation/visual/static.txt) · [资源索引](../ntr-master/validation/links.txt)。未编译或运行 Unity，命令见美术标准。
