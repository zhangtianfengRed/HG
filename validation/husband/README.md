# GearLab 住宅丈夫

[离线绑定姿势](bind.png) · [预制体](../../recreation/Recovered/Assets/Resources/GearHusband.prefab) · [动作控制](../../recreation/Recovered/Assets/ManakaRendering/GearHusband.cs) · [文件与 GUID](manifest.csv)

## 住宅行为

F7 进入住宅后，丈夫从客厅出发。[巡游脚本](../../recreation/Recovered/Assets/ManakaRendering/GearHusbandPatrol.cs)在 41 个节点、19 个停留点之间选路，覆盖客厅、餐厨、玄关、和室、洗衣间、一二楼浴室、主卧、次卧和书房。每次出发重新计算路径，选点时兼顾近处和近期较少去的位置，允许提前回访。客厅和餐厨连通，可绕过一楼客厅出生点。每趟步速在 0.88–1.26 米/秒内变化，步行动画同步调速。经过停留点有 27% 概率短暂停步，其中 30% 会重新选路。站立时随机改变朝向。

过门前等推拉门完全打开。丈夫主动打开的门有 55% 概率在双方离开门口后延迟 1.2–3.5 秒关闭。玩家操作会取消该门的自动关门，两人任一在门洞内都会阻止关门。

玩家挡路时先短暂停步，再优先往较近一侧推让，也可斜向推开。沿途检查胶囊空间、脚下支撑和高度差，用玩家 CharacterController.Move 移动，不瞬移。坐卧、未落地、隔墙或没有安全落脚点时不推。持续阻塞 1.4 秒后沿原路退回节点，接下来 8 秒选路时绕开玩家占用的路段。

默认站立停留 4–12 秒。到达空闲沙发时有 82% 概率坐 10–24 秒。使用住宅已有的 sit 条目（Roxanne 的 roxanne_motion_1 / clip324.anim），通过人形动画混合和根节点位置对齐座面。近旁有玩家或缺少坐姿片段时改为站立。坐下期间不向玩家提供该沙发。未增加其他房间的坐姿点。沿用原 NPC 走路、交谈和待机动作，未改骨架、材质、渲染、玩家装备、解锁和存档。

### 本体适配的持续未穿衣判定

每帧检查实际显示的上衣、下装、外套、连体装、泳衣和贴身衣物，套装按可见子件判断。只有发型、鞋袜、普通饰品或道具时，仍按未穿衣处理。独立规则 body/unclothed 不受脱下后两秒的计时限制，也不修改单件配置。丈夫视野内的胸部和髋部取较近的可见点，默认 3 米内直接暴露，超过 3 米且仍看得见时按每秒 64 点基值随距离衰减，默认视距 8 米内约每秒 48–58 点，最高 99。两个点均不可见且没有其他目击时，仍按全局延迟回落。该判定针对完全未穿衣，部分穿着沿用单件规则。

已静态核对判定入口，并用独立算例检查近处单点可见、远处持续可见、完全遮挡及恢复穿衣。未运行 Unity。

### 批量默认值

[可筛选明细](risk.csv) · [运行时默认表](../../recreation/Recovered/Assets/Resources/GearResidentDefaults.json) · [生成脚本](risk.py)

住宅读取 Resources 中的默认表，再叠加本机手动配置。「恢复默认」只清除选中项的手动值。批量生成不改本机设置、原游戏存档、模型、骨架、材质、动作包或玩家解锁。以下数量按目录键统计，同一片段可能有不同入口。

|状态|安全|可疑|高危|
|---|---:|---:|---:|
|穿着或装备|1403|282|115|
|脱下或移除后两秒|1275|277|248|
|动作库|413|141|1184|
|快捷操作及放下外套|28|8|3|

核对六个试衣目录、HypnoWorker 追加商店、三组发型、挂载道具、E 面板条目和 ActionSets 阶段表。剔除表情和共享隐藏动作。LoveRoom 有 312 个菜单别名沿用套内阶段的规则。Roxanne 宽裙和窄裙各两段、NTRMaster 的 Skirt · Up 和 Up_Skirt 适用后侧判定，默认 1.4 米。手动形变滑杆归零后不再计入该形变。前侧上衣动作使用胸部前方的目标点。只判断动作播放状态，不推断每一帧裙摆的实际高度。

日常穿搭、发型、普通配件和地面物品默认安全。单独可见的常规贴身衣物、泳装每秒增长基值为 8，距离为 0 表示不直接暴露。特殊状态、特殊装备及原动作表的高风险条目按名称和分组细分。无法明确归类且没有特殊标记的项目保留安全。穿着层 1、2、3 分别代表上身、下身、上下身外层。负数代表受对应外层遮盖的项目，任一匹配层存在时不计该项。移除后如果有匹配的替换外层也不计该次移除。该规则是按装备槽和已启用渲染器的保守估算，不能识别透明材质、布料开口、同一条目的不同配色及逐帧遮盖。

执行 risk.py 可重建默认表和明细，随后执行 patrol.py 核对唯一键、上下层遮盖、动作绑定和配置优先级。已静态核对 5,377 条规则，未编译或运行 Unity。实际可见方向、衣物覆盖与难度仍需试玩确认。

### 在试衣面板调整丈夫警觉

打开本体适配，在衣柜、已穿或动作页用原有搜索和筛选功能定位项目，点击「丈夫警觉」，再点项目展开。修改会自动写入 Unity 工程下的 UserSettings/GearResident.json，不写原游戏存档。若配置读取失败，界面会提示并停止写入。点「返回试穿」继续换装或播放。

- 风险有安全、可疑和高危三档，切换等级会恢复该档默认距离与增长基值。把暴露距离减到 0 就只增加怀疑。衣物按上表预设，可分开设置穿着时和脱下后 2 秒。按实际启用且未隐藏的渲染器统计，套装及可识别子件独立检查，隐藏或替换最后一个可见部件也会进入脱下计时。
- 动作支持前段、后段切换，「应用到整套」覆盖全部阶段，「应用到本页」覆盖当前搜索结果页的全部项目和阶段。E 动作面板悬停卡片时，R 循环风险，V 循环方向，整套卡片会修改所有阶段。表情不参与。
- 方向按玩家髋部朝向计算。任意侧按部位检查胸部或髋部，仅前侧检查胸部或髋部前方 12 厘米，仅后侧检查髋部后方 12 厘米。后侧要求丈夫站在玩家身后左右 60° 内，同时目标点位于丈夫视野且视线无遮挡。每条规则独立判断，取可见项目中最大的增长速度，任一可见项目达到暴露条件即暴露。
- 搜索「撩裙」可找到 Roxanne 宽裙提放和窄裙提放。根据 catalog.json 的 LiftWideSkirtStart / Stop（2999、3000）和 LiftTightSkirtStart / Stop（2946、2947）及 ActionSets.json 的 258、259、284、285 状态，四段默认设为可疑、仅后侧。可按实机姿势单独修改。
- 「全局设置」可调整视野、距离、增长倍率、回落延迟与速度、站立和坐下时长。面板显示本次判定、距离、所处方向和每秒增长值。详见[规则和编辑器](../../recreation/Recovered/Assets/Restored/GearRiskRules.cs)。

### 丈夫视线与怀疑度

以头部到各规则目标点的距离为准，正前方左右各 60°，最远 8 米。用住宅碰撞层检查墙、楼板、关门和家具遮挡，忽略丈夫自身。无风险动作、遮挡和视野外均不增长。3 秒没有目击后每秒回落 6 点。远处上限为 99，达到 50 时站立或行走中的丈夫停下看向最后目击点 1.6 秒。近处目击立即标为已暴露并显示 100，站立或行走时转向目击点 3 秒。F6 保留状态，退出住宅再进入重置。未加失败结算。

|动作|直接暴露距离|更远且仍可见|
|---|---|---|
|普通移动、表情、休息、日常手势|无|无|
|外衣切换、穿脱标记、外套开合中的张开及手臂动作|≤ 1.4 米|怀疑增长|
|动作库 intimate 标记的非表情动作、原版放下外套动作 10004|≤ 3 米|怀疑增长，速率为上一档两倍|

[住宅动作接入](../../recreation/Recovered/Assets/Restored/GearLabActions.cs)读取当前播放的动作和来源，动作库按来源及 ID 核对。衣物切换中的即时操作按短时间窗口判断。配置为可疑或高危的穿着状态在可见时持续计分。怀疑度复用住宅互动提示的样式。

### 本次巡游静态检查

[检查脚本](patrol.py)和[结果](patrol.txt)覆盖 779 组路线、开门时半径 0.28 米的 627,264 组竖向采样、9 扇门的双向开门触发、开关视线、客厅出生点两侧推让空间、坐姿包存在性、风险条目及 C# 语法。另核对四个提裙动作和八个独立方向、遮挡、距离算例，算例未执行 C#。楼梯段按梯级高差放宽地面容差。按下方环境设置运行 python -B -X utf8 validation/husband/patrol.py。模型检查 check.py 单独通过。带 --house 的综合检查通过门、家具和相机几何部分，随后 Restored/GearLab.cs 与 motion-manager/manifest.csv 的摘要不符。当前文件摘要与 chest-follow/motion/before/action-manifest.csv 中的记录一致。未覆盖历史清单。下方早期记录只描述初次接入。

未编译或运行 Unity。仍需实机检查上下楼脚底接触、转身、沙发坐起、门口双方阻挡、动作切换时机及提示显示。几何射线检查无法确认动态碰撞与实时视野。

[住宅加载](../../recreation/Recovered/Assets/ManakaRendering/GearLabHouse.cs)只在建立住宅实例时创建一次，跟随住宅根节点。F6 换房间保留同一实例。退出时随住宅停用并销毁动作图，再进住宅恢复起点。[更新入口](../../recreation/Recovered/Assets/Restored/GearLabActions.cs)传入玩家脚底位置。第 30 层显示角色，根节点第 2 层胶囊体参与住宅镜头避障，物理接触限定第 6 层玩家。未挂载原 NPC 控制器逻辑、道具、音效、其他外观渲染器或任务脚本。未接入女主装备、购买、解锁、事件及存档。

## 来源及读取

- [LoveHotel](../../../lovehotel/evidence/roster.csv) 的 level4 #10342 是 Man，引用 manAvatar 和 Man_Sex。#10339 是单独的手。未据此认定有适合住宅走动的完整日常动作。LoveRoom 的[现有接入](../../LoveRoom接入说明.md)主要使用女方片段。
- 本体 [NpcMale](../../recreation/Recovered/Assets/GameObject/NpcMale.prefab) 根 Animator #95384533402719018 直接指向 NpcMaleConbiniAvatar 和 Npc.controller。本体有多种同时挂载的外观。[生成脚本](build.py)按渲染器、网格 GUID、材质 GUID 筛选 Ikemen，保留原有骨骼和父子变换。脸、发直接引用源网格，身体使用分槽副本。未改本体预制体、原网格、Avatar、女主骨架或动作原件。
- [逐槽记录](../../服装资源明细.csv)里的前作 SelekaPack/Motions/WalkMale 与本体 WalkMale 在 m_Events 之前逐字相同。使用前作片段，关闭 NPC 动画事件，不触发 PlaySe。其余三段取自本体 AnimationClip。四段均核对本体 Npc.controller 的片段引用，各有 130 条 Animator 曲线。根运动关闭，位置按住宅局部坐标控制。

| 用途 | 来源标识 | 实物 |
|---|---|---|
| 面部 | 137653300586273391 | Face_18，NpcMaleIkemenFace，texture_01_2 |
| 头发 | 137911168391889544 | Hair_12，NpcMaleIkemenBody，texture_31_2 |
| 常服身体 | 137372509369336894 | Body_17 → GearHusbandBody.asset，两个槽均引用 NpcMaleIkemenBody 和 texture_31_2 |
| 待机 | NpcIdleMale.001 | 2 秒循环 |
| 行走 | WalkMale | 1 秒原周期，按步幅和 Avatar 比例调整速度 |
| 交谈 | NpcTalk1、NpcTalk2 | 各 2 秒，近距离交替触发 |

## 视觉与已知差异

原先两份简化 Cutout 材质已移到[修复前备份](surface-before)。预制体直接使用[工程适配表](../urp/materials.csv)中已有的 [NpcMaleIkemenFace](../../recreation/Recovered/Assets/Material/NpcMaleIkemenFace.mat) 和 [NpcMaleIkemenBody](../../recreation/Recovered/Assets/Material/NpcMaleIkemenBody.mat)。两份都是 Hidden/lilToonTransparent，队列 3000，阈值 0.001，预乘混合 One / OneMinusSrcAlpha，保留 ZWrite、背面剔除、原主图 Alpha、UV、零描边及关闭的反射和 MatCap。两张贴图沿用多级纹理、三线性和 8 倍各向异性。沿用住宅方向光、环境探针、ACES、调色、4× MSAA 请求和高质量 SMAA。

身体原单槽会把手臂和颈部也归入衣料。[分槽副本](../../recreation/Recovered/Assets/ManakaRendering/GearHusbandBody.asset)仅按这张图集的 UV 岛重新排列索引。原左下四分区的 5,506 面为皮肤，其他 3,871 面为常服和鞋。各面三个角均位于同一分区，源布局变更时生成器会停止。检查逐面核对原三角形、绕序、UV、法线、顶点、蒙皮和绑定矩阵，并采样边中点与面心。[GearLabLook](../../recreation/Recovered/Assets/ManakaRendering/GearLabLook.cs) 按槽写入属性块，脸与皮肤共用肤色处理，头发走头发分支，仅常服槽启用布料响应。未指定槽分类的角色仍沿用原规则。

面部、头发、身体分别有 69、31、94 个三角面中心在原图第 0 级取到 1 至 127 的 Alpha 值。这些是贴图采样计数，不能据此推断屏幕上有多少像素可见。[离线图](bind.png)核对绑定姿势、双线性取样和透明合成，未模拟 Unity 的受光、透明排序、景深和调色。

三个渲染器各有 118 个绑定。原 Avatar 的 136 条 Armature 路径中 79 条匹配，另外 57 条为按发型分组后路径不同的发束，保留源预制体直接骨骼引用。54 个人形关节名称唯一。源 Avatar 把可选 Jaw 名称记作多个发型分支内重名的 J_Sec_Hair1_03，未改映射。眨眼与口型使用 Fcl_EYE_Close 和 Fcl_MTH_A。实机仍需确认发束、下颌、动画混合和脚步。静态蒙皮后鞋底低于原点约 17 毫米，两个站位都加了等量高度补偿。

## 初次接入静态验证

[模型、脚本与住宅](static.txt) · [视觉和来源校验](visual.txt) · [衣料检查](fabric.txt) · [初次接入前记录](before)

从预制体回读 Transform、父子引用、材质、Avatar、动作和绑定权重。沿路线取 117 个中心，半径 0.34 米共 127,413 组竖向采样，最近出生站位相距 1.081 米，最小净高 2.676 米。校验覆盖 9 个门洞、7 个站位和 11 个家具点。未编译、运行 Unity 或验证实时碰撞。项目根目录下复查命令如下。

~~~powershell
$env:PYTHONPATH='D:/rev/tools/python-unity;D:/rev/projects/ntr-master/analysis'
$py=(Get-ChildItem $HOME/.cache/codex-runtimes/*/dependencies/python/python.exe | Select-Object -First 1).FullName
& $py -B -X utf8 validation/husband/check.py --preview --house
& $py -B -X utf8 validation/visual/cinema/fabric/check.py
& $py -B -X utf8 validation/visual/verify.py
~~~





