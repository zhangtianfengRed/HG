# GearLab 发型切换与预制体

## 本体适配统一入口

「本体适配 → 衣柜 → 发型」共 83 个条目，含原有 54 款、本体 5 款、任务 3 组和 HypnoCast 21 个角色原配款。按入口计数，含相同发型的不同角色配色。点「全部来源」可选「本体发型」「任务试穿」「催眠角色」，也可搜英文角色名、来源或原始节点名。选中这三个来源时自动切到发型分类，切回其他分类解除该来源筛选。保留原任务与角色展示页，前作 NPC 继续独立。

[接入代码](../../recreation/Recovered/Assets/Restored/SourceWardrobeHair.cs)使用同一套衣柜选择、卸下、套装覆盖、已穿列表和资源释放逻辑。[导入器](../../recreation/Recovered/Assets/Editor/GearStyleImporter.cs)处理 29 份 .gearstyle 输入、106 个渲染部件引用。运行时实例化预制体并绑定预览引用。首次打开工程需要完成 Unity 导入。

- 本体按 Player.prefab 中 Hairs 数组、HairType 和 MHair.records 指向的 Type 关联，保留原材质、发型自身的局部层级、动态骨和默认形变。原价来自 MHairRecord。可用编号 0、3、9、12、15。另 16 个配置缺网格或材质，不展示空按钮。预览副本提供原有躯干碰撞参数，绑定长发原来引用的碰撞体。
- 任务按玩家部件 code 分组。Apple Hair 5 件、Bob Hair 2 件、level2:808 单件，复用现有任务预制体的网格、材质和预烘通道。PL3414 发底不当作独立发型。
- HypnoCast 仅取[已核对的 87 个发型部件](cast.csv)，保留 21 位角色的原配色。使用原脸部网格三个坐标方向的 0.1% 和 99.9% 分位范围，对齐本体头部空间的顶部及前缘，缩放限制为 0.88～1.22。[拟合记录](fit.csv)列出比例、平移和另一侧的剩余偏差。仅给导入的试穿网格副本做刚性头部绑定，使用已烘焙摆动。未改原角色骨架。未按每根发束做头皮、耳朵或肩部碰撞拟合。

[配置与实物逐项追踪](local.csv) · [新入口静态检查](local.txt) · [统一衣柜统计](closet.txt) · [入口和资源校验](static.txt)。从工程根目录执行 `python -B -X utf8 validation/hair-switch/local.py` 核对输入。来源变更时先更新下方角色和衣柜索引，再给此命令加 `--write`。检查不涉及 Unity 编译或运行。

在「本体适配 → 衣柜 → 发型」点选替换，再点当前项卸下。NTR Master 的 kit-1、kit-3 自带发型，卸下覆盖它的单件时恢复原套装发型。手动隐藏套装发型后回到本体短发。独立发饰保留各自的槽位。

## 制作与读取

- [角色导入器](../../recreation/Recovered/Assets/Editor/GearActorImporter.cs)按 [57 份输入](../../recreation/Recovered/Assets/Resources/GearActors)生成 56 份 GameObject 预制体和 1 份体型网格。预制体含本体预览、23 份来源骨架、任务的 8 个发型子件、单列的 15 个前作 NPC 发型入口和 9 个外形选项。来源角色使用原有独立装备预制体，原玩家的 Avatar、骨骼层级和绑定关系不变。预览只读取原角色状态并跟随姿势。预制体失配时报告错误，不在运行时补建骨架。
- [本体副本](../../recreation/Recovered/Assets/Restored/MissionsPreview.cs)按预制体中的父子索引映射，使用默认短发所在的 Hair 分支。先前的名称筛选遗漏了 sakura_bob_A。发型互斥只影响原发的渲染，避开头带、夹子等名称中含 hair 的独立物品。原版默认发型使用预制体中的 DynamicBone，跟随玩家时跳过已模拟的发束，避免重复驱动。
- [衣柜导入索引](../gear-prefabs/wardrobe.py)以各来源 Hair 槽定位，套装与单件复用同一份网格。HypnoCast 依据[角色原件](../../../hypnoworker/evidence/cast-parts.csv)中核实过的[渲染器编号](cast.csv)单列。原始配色、开口、材质、动作和获取条件不变。不增加游戏来源，不混入 NPC。任务的 PL3414 发底保留现有规则。
- [发型导入](../../recreation/Recovered/Assets/Restored/GearHairBake.cs)使用头部绑定矩阵统一不同坐标系。按高度和距头部中轴的距离预烘左右、前后、扭转六个正负通道。固定顶部，靠近脸和肩部中轴时减小径向位移。导入阶段将渲染器和通道序号存入预制体。原版的体型模板和外形选项也改为预烘变形，运行时调权重。浓淡与体型现在独立相加，极端组合的贴合及法线效果需实机对照。

## 动态依据与边界

本体 Player.prefab 组件 114181696918890351 的 29 个根节点、50 Hz、阻尼 0.113、弹性 0.032、刚度 0.528、惯性 0.835 保留。LoveRoom 原包 Assembly-CSharp 的 LoveRoomHairPhysics 使用附着点运动、分深度惯性、阻尼、角度复原、位移限制以及瞬移重置。核对到 0.35 倍尺度和 45° 的复位阈值。猫又另有 LoveRoomNekomataBoneHairPhysics。Roxanne 可查到 MagicaBoneCloth 和 MagicaMeshCloth，LoveHotel、NTR Master 可查到 MagicaCloth。仅凭组件类型无法确认每款的绑定或数值。

HypnoWorker 的部分原配网格含多段发束，Roxanne 的部分发型仅有 Head 绑定。移植发型统一由 [GearHairMotion](../../recreation/Recovered/Assets/Restored/GearHairMotion.cs)在姿势同步后读取头部位移、旋转和重力方向，按长度调节阻尼与回弹。分步积分，隐藏、换装、传送、大角度跳变或长帧后复位。没有移植各来源的完整碰撞、逐链求解或插件。未修改角色骨骼。长发、大幅低头、肩部接触、帽子和配饰跟随仍需检查。

## 静态验证

更新目录后从项目根目录使用 D 盘工作目录执行 `python -B -X utf8 validation/gear-prefabs/actors.py --write` 与 `python -B -X utf8 validation/gear-prefabs/wardrobe.py --write`。Unity 下一次正常导入时生成预制体，初次有导入开销。仅检查时去掉写入参数，另执行本目录的 check.py 与 motion.py。

[结构](static.txt) · [动态采样](motion.txt) · [逐件结果](parts.csv) · [预制体引用](imports.txt) · [衣柜](closet.txt) · [逐槽索引](links.txt) · [视觉](visual.txt)

105 个发型与角色组合按模式重复计数，含 54 款本体适配、两种来源页的 15 款现有角色与 15 款原配预览、21 位独立角色。离线检查覆盖这些组合与另列的 23 个旧入口，采样 2,241,065 个顶点。单通道位移为满权重理论值。24、30、60、120、240 帧下做弹簧阶跃与回稳计算。未编译、未运行 Unity，未验证实际导入、帧耗或最终画面。
