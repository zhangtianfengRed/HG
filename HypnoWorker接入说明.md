# HypnoWorker V1.4 女主装备与动作

### 独立的催眠角色页

[角色对比和操作](HypnoWorker角色对比.md)列出 21 个原角色的 ID、脸部网格和默认穿搭数据。下文 Emma 单角色说明只适用于原催眠试穿页。


渲染更新见 [统一渲染与自动材质适配](渲染/统一渲染与自动材质适配.md)。1,327 份材质含 437 份商店配置，80 个反射槽使用环境反射回退。以下旧版材质描述仅作历史对照，未做 Unity 实机验收。

### 本体适配 · 套装分层

本体适配的 HypnoWorker 套装增加分层检查。依原包正面重叠顺序调整 mizupoyo、gals_uniform、houkago_wildcat、lapine、maid 的外层，保留角色、内层、贴图和骨骼权重。单独试穿同一部件也使用此形状。水手上衣与泳衣的正面间距中位数由 0.01 增至 9.13 毫米。正面与左右 35、55 度投影均未发现小于 0.5 毫米的近重合采样。模拟摆动一个方向仍有约 0.6% 的投影点顺序相反。lapine、maid 和 houkago_wildcat 仍有少量近重合。未编译或运行 Unity。 [分层数据](validation/wardrobe-fit/review/layers/layers.csv) · [斜视检查](validation/wardrobe-fit/review/layers/angles.csv)


### 2026-12-27 · 衣物状态与套装装饰联动

本体适配按 Roxanne 的 level1 玩家节点、材质槽和名称核对 53 个状态，加入双向切换。51 个同材质状态继承配色，另外两个保留原材质。52 个状态的常规款有原始衣料轨道，Daisuki_Bikini_Naked_Boobs 没有对应曲线，仅单独预览。63 个原片段、64 个服装部件、108 个变形通道，共 324 条关联。催眠试穿补入 10 个跟随套装的配饰。未改角色和原来源试穿。 [状态对应](validation/wardrobe-fit/review/states/pairs.csv) · [动作与变形](validation/wardrobe-fit/review/states/bindings.csv) · [适配部件](validation/wardrobe-fit/review/coverage/coverage.csv)


### 2026-12-27 · 鞋袜前掌与附加服装

本体适配更新 61 个部件，其中 39 个鞋类、15 个袜类、3 个套装和 4 个配饰。读取原始网格接缝、Manaka 当前 Foot_hill、原配袜子轮廓及脚部权重，追加衣物形变通道。Roxanne 的 Ribbon 和催眠试穿的 dazzling_ribbon 按实际胸前覆盖范围处理。合并后共 193 个部件。未动本体、骨骼和原版试穿。 [部件](validation/wardrobe-fit/review/coverage/coverage.csv) · [脚趾射线](validation/wardrobe-fit/review/coverage/rays.csv) · [摆动](validation/wardrobe-fit/review/coverage/poses.csv)


### 2026-12-27 · 贴合报警复查

本体适配 8 个部件的 22,909 个前胸采样点已用最近三角面、边和顶点复核。旧栅格以邻近面所在平面估算距离，16 个报警中 12 个误报，另 4 个确实穿入超过 1.5 毫米。取消阈值后另见 2 个浅穿点。全部集中在催眠试穿 revealing_tops（r189976）。局部调整 33 个顶点，其他 132 个部件数据逐字节一致。静止最小间隙 1.337 毫米，两方向模拟摆动最小 0.446 毫米。未编译或运行 Unity，未验证所有动作、面片交叉和衣物叠穿。 [逐件实测数据](validation/wardrobe-fit/review/tailor/eight.csv) 


### 2026-12-27 · 本体适配静态贴合

仅 GearLab → 本体适配读取 StreamingAssets 下对应来源的 Appearance/follow.json 和 follow.rxb。Roxanne 100 个部件，催眠试穿 33 个部件，含 15 个 Bra 部件。保留两个来源角色的原版试穿、原始动作、Manaka 模型及骨骼。 [逐部件结果](validation/wardrobe-fit/review/tailor/fit.csv) · [算法与复查](validation/wardrobe-fit/review/README.md)


## Manaka 本体适配与原材质复查

GearLab → 本体适配选择本来源。原配页同样使用新着色和待机逻辑。879 个 lilToon 材质、198 条附加贴图、96 个服装部件，默认待机 Milltina_Standing。衣料反光滑杆可以减弱原有高光，原值恢复为 100%。[核对与边界](validation/wardrobe-fit/review/README.md) · [原材质球](validation/wardrobe-fit/review/HypnoWorker-original.json) · [附加贴图](validation/wardrobe-fit/review/HypnoWorker-textures.csv)。未运行 Unity。

## 原配角色 Emma
本页默认使用女主 Emma 的 Milltina 试穿副本和 wolf 发型。角色、脸、衣物网格在 `Assets/StreamingAssets/HypnoWorker/Native`。点“隐藏外衣”检查贴身层，点“切回现有角色”对照旧版 Manaka 副本。装备和配色随角色切换保留。单独选整套时会替换相冲突的默认衣物。
[角色与测量说明](validation/wardrobe-fit/README.md) · [原始网格](validation/wardrobe-fit/HypnoWorker-native.csv) · [新增材质](validation/wardrobe-fit/HypnoWorker-materials.csv) · [新增贴图](validation/wardrobe-fit/HypnoWorker-textures.csv)
280 个部件使用原配试穿骨架，其中 16 个护士装部件从 Shinano 适配。17 双鞋和 16 个袜类部件共用足姿。鞋跟权重来自静态拟合。基础 bra、部分鞋袜、卷袖、裙腰和护士上装仍有风险。原始身形和衣物局部收缩分别处理，未改 Manaka 身体。

## 使用范围

主工程打开 `Assets/GearLab.unity`，入口为 **催眠试穿**，页内标识 HypnoWorker。与 Roxanne、任务试穿及原装备分别管理。按衣柜、道具、动作、已穿切换。选择整套或单件，展开详情可切换有原始配色的款式。单件可替代套装的对应槽位，袜类与鞋类分开。WASD、Shift 和 C 沿用当前角色的移动、跑步和蹲下。离开页签释放副本和按需加载的资源。

- 268 个选择项含 21 个整套入口、12 种发型、16 个袜类、17 个项链颈饰、4 个胸衣类、10 个内裤类、5 个内衣配件、8 个道具及 1 项联动效果。套装与单件共用网格，不能把选择项和配色数当成不同套装数。4 个胸衣类包含比基尼上衣。
- 动作页包含控制器去重后的 167 段人形片段。互动 1 至 5 按每五个 P 编号归类，按钮显示对应的原始名称和已知条件。部分片段被不同组共用。搜索 P 编号可跨组查找。部分动作原本依赖双人或多人站位，这里只保留女主一侧。
- 衣物形变有 6 项。Emma 的内裤、浴巾可在详情选择原形变，再用滑条手动调整。道具动作另有 3 项，包括两件道具的源局部动画和一个三部件同步效果。合计 9 个本地形变或动画入口，底层为 11 条数据。切换试穿不写原游戏存档，也不要求已购买。
- [逐件索引](../hypnoworker/evidence/items.csv)记录试穿键、组、原始渲染器、配色数及直接关联的形变。未确认动作的道具只提供手持展示。手持以目标手掌中点为测试锚点，两件具有百倍导入缩放的道具额外按 0.1 适配。手指抓握、接触位置、游戏内实时驱动和装备脚本尚未在 Unity 内验证。

## 数据来源与条件

原件位于 `F:/B2010.DN/B2010/PC/HypnoWorker V1.4/HypnoWorker_Data`。Unity 6000.3.11f1，IL2CPP 元数据 39。参见 [原件哈希](../hypnoworker/evidence/input.csv)、[资源路径](../hypnoworker/evidence/paths.json)、[原始脚本名与对象关联](../hypnoworker/evidence/behaviours.json)。未运行原游戏。未处理音乐、声音或来源游戏脚本的执行。

1. 主角路径 `heroinemodels/emma` 指向资源 #194348、Milltina #44248。Animator #188124 使用 Avatar #17670、Stage #17672。[原始节点与引用](../hypnoworker/evidence/emma.json)保留 19 份 OutfitPalette 和 10 份 HairPalette 以及 EmmaToys 下的单独预制体。女主身体和脸单列为原配试穿角色。排除了街道行人、NPC、男方、店员及只有场景级引用的资源。
2. 护士装在 Emma 的 #194647 中有 16 个空目标。Shinano 也出现在原作 [女主表](../hypnoworker/evidence/heroines.bytes) 和动作开放表。她的 #194896 使用相同的 mero_nurse 名称及完全一致的 15 组配色与材质路径，且有 16 个有效渲染器。仅借用这些服装节点，并按其自身绑定姿势适配。没有替换玩家模型。依据见 [配色解析](../hypnoworker/analysis/palette.py) 和 [对应记录](../hypnoworker/evidence/palettes.json)。
3. [原始开放表](../hypnoworker/evidence/unlocks.csv)从 text/unlocks #13429 提取，共 50 项。服装、内衣、发型等货架为初始开放。货架的状态不足以确定每件商品的购买状态。摊位 1000 为地点费用，不能当道具价格。详情里未确认的单件条件按未知处理。
4. [原始条件到动作的对应](../hypnoworker/evidence/position-gates.csv)通过 IntimacyMotions #194377 内紧邻的日文名称和 P编号_Standby 状态建立，再由 [状态到片段](../hypnoworker/evidence/states.csv) 和 [动作哈希](../hypnoworker/evidence/animations.csv) 对应到动作包。25 组内 21 组与 pos. 键完全相符，其中 P8 初始开放，20 组有角色相关条件，P13 至 P16 未见单独条件，均可预览。组合动作只导入女主控制器的引用。
5. [局部动画索引](../hypnoworker/evidence/local.csv)可回查 Lotion #13444、Vibe #13445、Kyousha #13718、EmmaPantiesAside #13369 与两份浴巾形变 #13327、#13379。内衣参考的 2297 个顶点逐序对应，浴巾为 2532 个顶点。只把变化作用于导入网格。商店、场景、对手、事件、其他人物的手部轨迹不自动加入。

## 材质与缺图排查

目标文件在 [StreamingAssets/HypnoWorker](recreation/Recovered/Assets/StreamingAssets/HypnoWorker)。从 catalog.json 的 items 找 parts，再按 meshes 的 mats 到 [原始材质](../hypnoworker/evidence/materials.csv) 查材质槽和贴图 ID。用 [贴图索引](../hypnoworker/evidence/textures.csv) 查询资源文件、原偏移、长度及哈希。没有独立 .resS 路径时，按 ID 到 resources.assets 查内嵌对象。默认材料、服装配色、发色及 Luxe、Legwear 都已登记。150 份材质未指定主图，部分丝袜使用纯色、透明度和第二法线图。为透明材质另配 SourceWearBlend，其他使用 RoxanneWear。两个兼容着色器没有逐项复现源着色器全部叠图、描边、反射或动态效果。

## 验证情况

[静态结果](../hypnoworker/evidence/validated.json)和 [发布清单](../hypnoworker/evidence/manifest.csv)包含 280 个网格、887 个材质、457 张贴图，1417 个配色选择含套装和单件的重复引用。按用户要求不编译、不运行 Unity。已核对包内索引、哈希、网格权重、贴图解压、局部动画帧大小、控制器片段和 C# 语法树。未验证 Unity 导入、材质编译、动画实际播放、体型贴合及操作手感。

## HypnoWorker 1.4 多角色商店补录

从 GearLab → 本体适配 → 催眠试穿 → 衣柜 → 角色衣柜选择来源角色。原配页仍为 Emma。选「まゆ」后进入「角色原装」可选开衫制服，按截图九个部位搭配，领饰推定为 psu_ribbon_tie。原包在 F:/B2010.DN/B2010/PC/HypnoWorker V1.4。
21 个角色取自 heroinemodels 与 13322.txt，排除 npc1、officer、officer2。OutfitPalette 共 41 种标识，原 19 种，本次补 22 种，新增 97 个配色选项。另有 17 组按节点组合的原装、单件或替换款，以及复用已有部件的截图搭配。共增加 295 个入口，包含 255 个单件。按款式复用代表角色的网格和配色，原装组合及同体型归属按节点推断，不代表逐角色商店价格和所有形态均还原。原始角色选择只筛衣物，不切身体、动作或道具。
道具核对见 resources.assets 的 EmmaToys，8 项已在道具 → 特殊道具。Egg 13025 属 Rotor。手铐 10208 与 12983 关联警员，未接入。13429.txt 的 stall 价格 1000 是地点费用。biyaku 找到图标及音效，未确认独立网格。未改存档或购买逻辑。
D:/rev/projects/hypnoworker/evidence 下 roster.csv、shop-roles.csv、shop-fit.csv、shop-index.csv 分别记录原配置、角色关联、静态贴合和入口。工程 StreamingAssets/HypnoWorker/Shop 使用独立网格和压缩贴图，兼容材质，不含原版全套着色效果。255 个网格、437 个材质、299 张贴图。静态估计 1122706 顶点中 3466 个仍可能穿入，分布于 42 个部件，优先复查 Manuka_underwear_stocking、Rindo_stocking、IchigoNeko_shoes、MoeOL_Shirt1L/R。未运行或编译，移动、画面与叠穿待测。
在 D:/rev/projects/hypnoworker 按原 Python 环境运行 python -B analysis/shopcheck.py 和 python -B analysis/syntax.py。生成依次用 roster.py、kits.py、shoptex.py、shopgeo.py、shopcheck.py。shopui.py 用于首次集成，后续保留主工程手工修改。

## 多角色衣柜 42 件静态修正与商店分类复核

GearLab → 本体适配 → 催眠试穿。上次新增的 255 个网格只改 42 个，另外 213 个逐段一致。只写 Shop 的 meshes.rxb 和对应 catalog.json 偏移、长度，未改试穿脚本、材质、角色或骨骼。Player.prefab、Selestia_body.asset 的前后 SHA256 见 D:/rev/projects/hypnoworker/evidence/repair42-protected.csv。
原统计为 3466 个疑似穿入顶点。按原网格重做鞋袜足姿、躯干贴合及近表面权重。Manuka 与 Rindo 袜类按原始收起通道去掉隐藏部分。Moe 上衣用未塞腰形态。Highleg、Apron_pants、Cloth_dress 处理了推定在身体内部封口的扇面，须留意收边。以实际保存的单精度顶点复核，196642 顶点的旧射线测试无负值，504563 条边中点及 309973 个面中心先作射线筛查，再对可疑点做三轴双向交点奇偶检查，至少 4 票判为穿入，复核后 0 个命中。这个结果不能排除采样点以外的穿插、脚底误差、布面折痕或动态穿模。未运行或编译 Unity。
原始记录 shop-fit.csv 作为历史基线，新数据以 evidence/repair42.csv 为准。只读检查在 D:/rev/projects/hypnoworker 使用原 Python 环境执行 python -B analysis/verify42.py 和 python -B analysis/shopcheck.py。原版重建后需保留 before42.json、before42.rxb 并运行 raw42.py、repair42.py，确认后再执行带 --deploy 的修正。下一步使用 GearLab 检查鞋袜、胸衣、内裤和上衣的行走与蹲姿。
商店截图八项中，衣装和内衣已按类接入，20 个胸衣、27 个内裤、36 个袜类入口，含不同状态及同款。发型原包 20 种 HairPalette 名，10 种有同名试穿入口，另有 hair、kitano 两项。逐角色映射见 evidence/shop-hair-audit.csv。未接入胸型切换、体毛、性格文本、语音与体型切换。角色筛选只换衣柜，不替换角色。

## HypnoWorker 外形试穿 · 后续更新

GearLab → 本体适配 → 催眠试穿 → 外形。此处更新了上一轮中未接入的胸型、体毛、体型。性格文本和语音仍未接入。胸型可调大小。体型含身高、大腿、臀部、胯宽、腰围、腹部、上臂。体毛默认关，开启后可选原款、01–08，调浓淡、色相、饱和度和明度。可在面板内重置，退出该预览时丢弃选择，不写存档或原角色。
原包证据位于 D:/rev/projects/hypnoworker/evidence，13390.txt 前七项为体型标签，resources.assets 的 190831 → 12458、4841 为 Emma 原网格和材质。原款和八个 Mix_pattern 及 All_Flat、All_Thick 使用原形变，按 1102 组连接网格将根部贴到 Manaka 表面并重算权重。使用兼容着色器，共用 Emma 样式，不逐角色切换来源网格。控制范围为目标适配值，未复原原游戏每件衣物的胸型限值或角色骨骼缩放公式。
原网格的只读副本另存为独立可读模板，只有开始局部调节时才实例化。运行时用相同空间形变处理副本和已穿衣物，身高用试穿外层整体等比缩放 ±8.5%。不改原文件、关节、身体物理或真实玩家。零值为初始形态。静态复查见 figure-assets.csv、groom.csv、figure-extremes.csv。128 组极值中，18601 顶点身体网格未见有效三角面法向反转。已验证 9 组体毛数据、78 个绑定槽索引范围、权重、脚本语法、原资源哈希。上轮 42 件的复查数据对应初始身形，未验证全部体型下的穿模、动态效果、光照及界面交互，未编译或启动 Unity。
复查时在 D:/rev/projects/hypnoworker 使用原 Python 环境执行 python -B analysis/figure_verify.py 与 python -B analysis/verify42.py。生成顺序为 figure_source.py、figure_data.py、figure_deploy.py。部署脚本保留原脚本快照并防止重放覆盖后续手工修改。下一步在已有 GearLab 试穿时检查极值、走动、换衣、重置与切页。

## HypnoWorker 渲染资料库

已整理 D:/rev/projects/secret-flasher-manaka/渲染/HypnoWorker/README.md 和 材质浏览器.html。原包 PC_RPAsset 使用 URP，当前工程保留内置管线。145 个 Shader 对象、5090 个材质、29428 个纹理绑定。437 个 Shop 材质仍走兼容路径。离线索引已回读，角色及接入状态查询逻辑验证通过。仅静态核对，尚未切换管线或编译，未验证运行时效果。更新资料时在 D:/rev/projects/hypnoworker 依次执行 python -B analysis/render_inventory.py、python -B analysis/render_index.py、python -B analysis/render_view.py。下一步优先核对 Shop 的额外遮罩和材质配置，再做 GearLab 可切换对照。
