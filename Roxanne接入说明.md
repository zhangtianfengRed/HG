# Roxanne 0.9.1 Itch 主角资源

渲染更新见 [统一渲染与自动材质适配](渲染/统一渲染与自动材质适配.md)。424 份材质、2,084 条贴图关联，3 份专用效果采用近似映射。以下旧版材质描述仅作历史对照，未做 Unity 实机验收。

### 2026-12-27 · 衣物状态与套装装饰联动

本体适配按 Roxanne 的 level1 玩家节点、材质槽和名称核对 53 个状态，加入双向切换。51 个同材质状态继承配色，另外两个保留原材质。52 个状态的常规款有原始衣料轨道，Daisuki_Bikini_Naked_Boobs 没有对应曲线，仅单独预览。63 个原片段、64 个服装部件、108 个变形通道，共 324 条关联。催眠试穿补入 10 个跟随套装的配饰。未改角色和原来源试穿。 [状态对应](validation/wardrobe-fit/review/states/pairs.csv) · [动作与变形](validation/wardrobe-fit/review/states/bindings.csv) · [适配部件](validation/wardrobe-fit/review/coverage/coverage.csv)


### 2026-12-27 · 鞋袜前掌与附加服装

本体适配更新 61 个部件，其中 39 个鞋类、15 个袜类、3 个套装和 4 个配饰。读取原始网格接缝、Manaka 当前 Foot_hill、原配袜子轮廓及脚部权重，追加衣物形变通道。Roxanne 的 Ribbon 和催眠试穿的 dazzling_ribbon 按实际胸前覆盖范围处理。合并后共 193 个部件。未动本体、骨骼和原版试穿。 [部件](validation/wardrobe-fit/review/coverage/coverage.csv) · [脚趾射线](validation/wardrobe-fit/review/coverage/rays.csv) · [摆动](validation/wardrobe-fit/review/coverage/poses.csv)


### 2026-12-27 · 本体适配静态贴合

仅 GearLab → 本体适配读取 StreamingAssets 下对应来源的 Appearance/follow.json 和 follow.rxb。Roxanne 100 个部件，催眠试穿 33 个部件，含 15 个 Bra 部件。保留两个来源角色的原版试穿、原始动作、Manaka 模型及骨骼。 [逐部件结果](validation/wardrobe-fit/review/tailor/fit.csv) · [算法与复查](validation/wardrobe-fit/review/README.md)


## Manaka 本体适配与原材质复查

GearLab → 本体适配选择本来源。原配页同样使用新着色和待机逻辑。372 个 lilToon 材质、120 条附加贴图、204 个服装部件，默认待机 Idle_long。衣料反光滑杆可以减弱原有高光，原值恢复为 100%。[核对与边界](validation/wardrobe-fit/review/README.md) · [原材质球](validation/wardrobe-fit/review/Roxanne-original.json) · [附加贴图](validation/wardrobe-fit/review/Roxanne-textures.csv)。未运行 Unity。

## 原配角色 Roxi
本页默认使用主角 Roxi 的试穿副本。主角身体和脸独立存放在 `Assets/StreamingAssets/Roxanne/Native`，基础发型为 Base_Hair。点“隐藏外衣”检查贴身层，点“切回现有角色”对照旧版 Manaka 副本，保留单件、套装和配色。原玩家和骨架不变。
[角色与测量说明](validation/wardrobe-fit/README.md) · [原始网格](validation/wardrobe-fit/Roxanne-native.csv) · [新增材质](validation/wardrobe-fit/Roxanne-materials.csv) · [新增贴图](validation/wardrobe-fit/Roxanne-textures.csv)
按 [ShoesLogic](../roxanne/analysis/refs/ShoesLogic.cs.txt) 还原 22 双鞋的鞋跟数值，5 个袜类部件参与联动。377 个穿戴和随身部件使用原配网格，另 136 个地面部件沿用原文件。ThighHighs 和部分拉下状态仍有几何风险，实际画面和移动待验证。

进入主工程 `Assets/GearLab.unity`，切换到 **Roxanne**。衣柜里单列胸衣、内裤、袜类、项链颈饰、套装、状态件等。道具页包含随身、特殊、手持、装备、放置以及掉落物。详情显示原商品名、配置条件、原款和配色，以及相关动作。搜索当前大类。鞋袜独立。WASD 移动、Shift 跑、C 蹲，移动结束当前动作预览。切出页面会释放试穿用资源。

## 来源和复查路径

- 来源为 `F:/Roxanne0.9.1Itch/Roxanne/Roxanne_Data`，Unity 2019.4.41f1 Mono。[原件清单](../roxanne/evidence/input.csv)记录 SHA256。只读处理，没有运行来源游戏。
- 目标为本项目 Unity 2022.3.62f3。[目录](recreation/Recovered/Assets/StreamingAssets/Roxanne/catalog.json)中的 key 是试穿键，parts 对应 meshes.rxb 中的偏移和材质 ID。按 [材质表](../roxanne/evidence/materials.csv) 查贴图 ID，再在 [贴图表](../roxanne/evidence/textures.csv) 查原始 .resS 文件、偏移、字节数和哈希。内嵌图用前缀资产文件名和冒号后的 PathID 查找。主图为空的 46 个源材质保留颜色和现有贴图，不能以同名图猜补。
- [主角引用](../roxanne/evidence/character-level1.json)中 Roxi #38557 同时持有控制、库存及 Animator。OutfitLoader #456437 与 10 个界面列表按槽序及原节点名交叉匹配，156/156 名称相符。level1 至 level7 的槽号、名称及网格引用相同。排除路人、AI 和脚本，主角身体和脸仅用于本页原配角色，另有两个无材质 TRBodySuit_Common 辅助网格只存证据，不提供试穿。
- [商品索引](../roxanne/evidence/gating.csv)记录 195 条配置，180 条关联到主角服装或道具，另 15 条为身体贴图类 Paint，不覆盖现有角色皮肤。156 个衣柜条目中默认 6，非默认 150，后者 147 个在 WaifuShoppingLogic 商品数组内。其余 3 个是 Blindfold、Medical Plasters 的关联项和 Bondage Rope，不能仅凭售价推断获得方式。默认、存档购买标志、联动、等级、金币分别见 [ShopItemData](../roxanne/analysis/refs/ShopItemData.cs.txt) 和 [商店](../roxanne/analysis/refs/WaifuShoppingLogic.cs.txt)。不推断某个存档的当前状态。
- [VegLogic](../roxanne/analysis/refs/VegLogic.cs.txt) 22 个配置的 60 个非空节点引用全部匹配。[选项表](../roxanne/evidence/options.json)保留重复显示名称。PlaceLogic #460086 两个放置项都叫 Camcorder，实际预制体 #5081 和 #3713 分别为摄像机及地面互动道具。另有 Inventory_System #460087 的 101 个掉落外观。掉落物仅摆放，未复刻拾取流程。
- [动作表](../roxanne/evidence/animations.csv)保留源片段哈希、控制器和路径。293 段来自玩家 #3246，另 38 段仅在相同 Avatar 的主角预览 #3244/#3245 中出现，界面标为预览。329 段带人形绑定，另两段使用来源表情采样。原事件不执行。[分级动作](../roxanne/evidence/emote-level.csv) 26 项通过 Emote 等值条件关联，[状态](../roxanne/evidence/states.csv) 和 [过渡](../roxanne/evidence/transitions.csv) 可回查。商店与等级均不阻挡试穿，不改来源存档。
- [关联依据](../roxanne/evidence/associations.csv)区分原始道具曲线与按片段名归类的快捷预览。4 段道具专用动作把原局部平移按源骨骼权重分配给装备自身的临时形变，详见[采样](../roxanne/evidence/prop-motion.csv)。其他关联只便于点播，没有凭名称自动触发穿脱、任务、购买、音效或剧情。特殊骨骼旋转、物理、脸部附加轨及原材质着色并未逐项复现。
- 切回现有角色时使用的[网格记录](../roxanne/evidence/meshes.csv)和 [构建脚本](../roxanne/analysis/geometry.py)记录从源绑定姿态到现有身体 78 个绑定槽的映射。单权重网格按索引读取、贴身件按身体表面局部外推。仅在试穿副本加渲染器，原骨骼和 Avatar 文件不变。RoxanneWear 为兼容着色器，两个双子网格掉落件复用其唯一材质。

## 核对边界

[静态核对](../roxanne/evidence/validated.json)逐项回读 399 个选择项、446 种配色、513 个渲染部件、417 个材质、315 张贴图与 331 段动作。检查三角面、权重、绑定槽、主角引用及动作包路径。399 包括不同状态和掉落物，不代表 399 套服装。未在 Unity 运行，实际贴合度、动态穿插、渲染、动作重定向与操作体验待验证。按用户要求后续只做静态检查。
