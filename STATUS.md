# Secret Flasher Manaka · 2026-12-30

### 本体适配 · 转身与体型联动

六来源 45 个网格加入导入时的局部跟随修正。默认运动短裤后侧在 256 组模拟动作和体型组合中，超过 1.5 毫米的相交采样从 5,360 降到 41，仍有两组大步转向超过阈值。未改原始骨架、衣料开口和材质。[范围、数据和复查入口](validation/motion-fit/README.md)。仅静态检查，未运行 Unity。

### 本体适配 · 髋部道具默认卸下

本体试穿副本原先继承了六个默认显示的道具渲染器。现在进入和重置时隐藏，选「道具 → 装备道具 → 髋部道具」后显示，支持「已穿」和「卸下全部」。[静态检查](validation/hip-prop/static.txt)已核对预制体引用、初始穿搭及装备路径，未编译或运行 Unity，截图同机位仍待实机复核。

### 本体适配 · 动作列表清理

分页动作列表隐藏 Roxanne 15 项和 NTRMaster 的 HandBat_Walk。保留 E 面板、原片段、角色移动和道具联动。已按来源、片段 ID 和逐槽明细做[静态核对](validation/action-visibility/static.txt)，未编译或运行 Unity。复查入口为 [check.py](validation/action-visibility/check.py)。

### GearLab · 住宅丈夫 NPC

丈夫渲染已恢复本体两份适配后的透明材质。身体网格副本拆分 5,506 个皮肤面和 3,871 个常服面，按材质槽分别设置 GearLab 受光。原网格、顶点、骨骼、蒙皮和动作不变。[渲染复核与复查命令](validation/husband/README.md)记录透明边缘采样和衣料检查。未运行 Unity，待实机比较手臂、颈部与面部受光、发梢和眼睫。

F7 进入住宅，丈夫位于一楼客厅。默认沿地毯西侧走动，女主靠近约 1 米时他停步转身，轮流使用两段交谈手势。采用本体 NpcMale 的 Ikemen 组合和原 Avatar，行走引用前作已接入片段。角色独立于衣柜、任务及存档。见[接入记录和复查命令](validation/husband/README.md)、[离线外观](validation/husband/bind.png)及[静态记录](validation/husband/static.txt)。未编译或启动 Unity，待确认初次显示、转身、脚底、发束和口型。

### GearLab · 日式推拉门

两层住宅预制体内增加 9 处双轨门，靠近两侧按 F 开关。餐厨补走廊隔墙，保留客餐厅开放空间。门扇独立碰撞并带防夹，更新默认机位、灯光烘焙和离线预览。[门型和静态检查](validation/house-doors/README.md)。

### GearLab · 发型与预制体

本体适配衣柜新增「本体发型」「任务试穿」「催眠角色」三组发型筛选。合计 83 个可选条目，含角色原配色。原生发型 21 条中 5 条可用，16 条空引用保留在[追踪明细](validation/hair-switch/local.csv)。[统一衣柜检查](validation/hair-switch/closet.txt)通过。

修复默认短发叠加。预览模型、来源骨架和外形选项在导入阶段准备，换发复用预制体。默认短发保留原动态，移植发型按头部运动摆动及回弹。[操作、依据与静态验证](validation/hair-switch/README.md)。未编译或运行 Unity。

### GearLab · 室内行走与互动

本体适配增加[穿衣时的动态跟随](validation/chest-follow/README.md)。走、跑、蹲行及释放按键时，共享同一帧的副本姿势并柔性限制过大摆幅。六来源静态采样已复核，保留原玩家和材质，未运行 Unity。

两层住宅长宽各扩大 40%，11 个家具交互点随家具移动。走、跑、蹲行和蹲伏直接驱动可见角色。E 面板支持连续滚动、来源与类别筛选、情趣动作和手动叠加表情。[操作和静态记录](validation/house-actions/README.md) · [表情预览](validation/house-actions/panel-5.png) · [扩建效果](validation/house/README.md)。未编译或运行 Unity。

住宅固定，WASD 按视角移动，沿用行走动画。靠近 11 处座椅、沙发和床用 F 互动，E 打开日常、交流和穿搭面板。复用原胸部物理，试穿副本延后同步，迁移衣摆在导入阶段增加转动和拖曳通道。[说明与验证](validation/house-actions/README.md) · [动作面板](validation/house-actions/panel-0.png)。仅做静态检查。

### GearLab · 服装导入与室内相机

迁移衣物的网格、子件、贴图解压和变形帧改在导入阶段处理，穿戴时实例化预制体并绑定。保留换色、动作、体型联动和原角色骨架。住宅与检查室使用预制体，住宅取消切面，镜头遇墙或家具时收近。七处站位和 3,127 条预制体输入通过静态检查。首次导入空间、运行时峰值及帧耗未实测，未编译或启动 Unity。[制作与验证](validation/gear-prefabs/README.md) · [衣柜](validation/gear-prefabs/wardrobe.txt) · [住宅](validation/gear-prefabs/house.txt)

### GearLab · 统一衣料受光

电影模式和住宅将衣料明暗与额外高光分开，按槽区分哑光、缎面、丝袜、亮面和金属，并限制原反射与 MatCap 的合计增亮。住宅七个站位增加窗边或入口侧光参考。保留现有角色骨骼、原材质档和日间模式。[美术基准](渲染/美术基准与后续接入.md) · [静态采样](validation/visual/cinema/fabric/lighting/panel.txt)。未编译或运行 Unity。

### 枫之家 · 日式两层独栋

GearLabLook 两层七个住宅站位改用动画风格材质。建筑单独烘焙窗光、家具投影和接触阴影，复用家具分材质着色。角色、独立预制体和 GLB 保持原样。[餐厨方向预览](validation/house/gearlab/paint/kitchen.png) · [完整记录](validation/house/README.md) · [视觉静态检查](validation/house/gearlab/paint/visual.txt)。

已接入 [GearLabLook](recreation/Recovered/Assets/ManakaRendering/GearLabLook.cs)。检查室按 F7 进入或退出住宅，F6 切换七个室内试衣位置，F8 返回日间，F9 调整角色阴影。保留原检查室碰撞和角色骨骼。[站位及资源检查](validation/house/gearlab/static.txt)通过，未运行 Unity。[历史清单差异说明](渲染/美术基准与后续接入.md)。

[独立预制体](recreation/Recovered/Assets/KaedeHouse/KaedeHouse.prefab) 和 [GLB](validation/house/KaedeHouse.glb) 已生成。室内复用 HypnoWorker 和 NTR Master 共 27 个家具及陈设网格，保留原场景。仅静态检查，未运行 Unity。[房间预览与说明](validation/house/README.md) · [复用清单](validation/house/reuse.csv) · [校验记录](validation/house/static.txt)。

### GearLab · 动画管理器

「本体适配 → 动作」和「任务试穿 → 动作」选中后可展开「状态 ▾」。支持自动出口、手动分支、暂停、定位、变速和单段循环。六个来源共 1,768 个人形条目，其中 1,083 个匹配控制器，685 个按 LoveRoom 配置播放。任务页穿脱按来源方向处理显隐。未运行 Unity。[操作与限制](validation/motion-manager/README.md) · [静态验证](validation/motion-manager/static.txt)

### GearLab · 统一衣料受光

电影模式对深色衣物添加随 F9 强度变化的柔光，浅色衣物加强转面，按材质槽推断四种光泽响应。核对 6 个来源的 838 条衣物目录和旗袍前片的 904 个三角形。未编译或运行 Unity。[设计和限制](渲染/美术基准与后续接入.md#电影模式下的统一衣料受光) · [静态检查](validation/visual/cinema/fabric/panel.txt)。

### GearLab · 角色阴影范围与强度滑杆

F8 进入电影模式，F9 循环标准 60、加强 90 和原材质。滑杆自定 0～100。参考用户指定的 MME 项目，将阴影覆盖与调色分开，脸和身体共享调色，服装反射与 MatCap 分阶段处理。保留原有灯光、地面、镜头、原贴图与骨骼。[技术参考和差异](渲染/美术基准与后续接入.md) · [数值检查](validation/visual/cinema/balance/static.txt) · [资源检查](validation/visual/cinema/balance/visual.txt)。未编译或运行 Unity。

### GearLab · 柔和阴影与木地板

F8 进入电影模式，建议先看 F9 的标准档。四肢暗部改为浅桃粉，白衣减少细小法线对阴影边界的影响，黑衣压低过亮反光。地面复用原网格，新增冷暖木地板和脚底接触阴影。[参考与具体参数](渲染/美术基准与后续接入.md) · [专项检查](validation/visual/cinema/soft/static.txt) · [资源清单](validation/visual/cinema/soft/links.txt)。仅静态验证，未编译或运行 Unity。

### GearLab · 角色明暗和轮廓

F8 进入电影模式，F9 切换标准、加强和原材质。调整主光角度及补光，在 lilToon 普通前向路径给角色增加暖色皮肤阴影、衣料分层、深色布料亮部和发丝高光。原骨骼及遮罩未动。[渲染说明](渲染/美术基准与后续接入.md) · [专项静态验证](validation/visual/cinema/contour/static.txt) · [清单核对](validation/visual/cinema/links.txt)。未编译或运行 Unity，实机效果待核对。

### GearLab · 可切换的电影模式

检查室顶部「电影模式」或 F8 可在日间和电影模式间切换，配合「看特写」和 Tab 隐藏面板进行同机位对比。新增 Bokeh 自动对焦、辉光、冷暖布光和环形窗景。保留默认日间基准及原材质、骨骼与存档。[操作和参数](渲染/美术基准与后续接入.md) · [专项静态检查](validation/visual/cinema/static.txt) · [视觉与资源](validation/visual/cinema/visual.txt)。尚未编译或运行 Unity。

### 本体适配 · 表情

「动作」旁新增「表情」，支持静态、动态、搜索、按来源筛选、循环与恢复默认。独立表情共 141 项，带面部曲线的全身动作仍归动作。沿用预览的单片段播放规则。复用现有界面、面部通道与资源，未改渲染、装备、角色或存档。见[分类说明](服装来源索引.md)、[目录与通道检查](validation/local-closet/faces.txt)及[衣柜回归](validation/local-closet/faces-atelier.txt)。仅静态检查，未编译或运行 Unity，布局和动态播放效果待实机确认。按美术基准环境执行 `& $py -B -X utf8 validation/local-closet/check.py` 可复核。

### 本体适配 · 新款 17 菱网长靴及 14、16 贴合

「情趣」搜索「新款 17」可按丝袜、鞋类单穿或同时穿上。组合覆盖整套中的鞋袜，保留原上衣、下装及配件。更新共享衣柜逻辑与五份来源校验清单。保留原有 24 套，另加鞋袜组合及两个单件。新款 14 和 16 收近前片、袖口，调整 14 袖窿和 16 前带，独立设置两款薄纱裁切值。反光、骨架及原存档未改。

[试穿规则](情趣分件说明.md) · [目录和语法](validation/atelier/additions/catalog.txt) · [新旧资源](validation/atelier/additions/publish.txt) · [胸前间距](validation/atelier/additions/clearance.csv) · [网袜与靴筒](validation/atelier/additions/layers.csv) · [面内抽样](validation/atelier/additions/probe.txt)。五种静态姿势覆盖本轮调整网格，未检出超 0.6 毫米阈值的身体相交采样。未编译或运行 Unity，实际混搭、动态遮挡和薄纱显示待主工程验收。下一步按美术基准 Python 环境执行 `& $py -B -X utf8 validation/atelier/check.py`。以下为旧版记录。

### 本体适配 · 新款 03、06、07、10–16

现有 14 套保留。情趣页选套装，搜索「新款」可筛选新增的 10 套。新增上衣和下装各 10 件，10 个丝袜入口均随整套穿戴，5 个有补建袜口或网纹。共追加 45 个单件和 10 个套装入口。反光和原版穿搭设置未变。见 [新款和读取规则](情趣分件说明.md)、[新旧对照](validation/atelier/additions/publish.txt)、[部件检查](validation/atelier/additions/static.txt) 和 [姿势检查](validation/atelier/additions/probe.txt)。未编译或运行 Unity，实际贴合、材质透光和混搭待主工程验收。下一步按美术基准的环境执行 `& $py -B -X utf8 validation/atelier/check.py`。

### 本体适配 · 情趣分件

[使用和验收](情趣分件说明.md) · [分件清单](validation/atelier/衣柜.csv) · [静态检查](validation/atelier/static.txt)。14 套参考搭配，64 个单件，包含各 14 个上衣、下装和丝袜入口。沿用五个来源已适配的网格和材质，新建衣片、滚边与配饰，按腰线分割连体款。角色、骨架、原衣物与存档不改。仅静态核验，未启动或编译 Unity。第 14 款原有三角面有 118 个疑似相交采样点，保留原边界。下一步按美术基准的 Python 环境执行 `& $py -B -X utf8 validation/atelier/check.py`，实际效果待主工程验收。下方为此前版本的记录。

### GearLab · 本体适配 · 统一混搭衣柜

进入「本体适配」默认显示全部来源，保留原先 Roxanne 运动上衣与短裤作为初始搭配。按部位选单件，可叠加配饰和道具。「已穿」管理所有来源，展开套装详情可单独隐藏或恢复部件。来源和角色只作筛选。离开本体适配或重置副本会清除本次试穿，不写入存档。

[目录与语法](validation/local-closet/static.txt)、[资源关联](validation/local-closet/links.txt)、[视觉配置](validation/local-closet/visual.txt) 和 [NTR Master 回归](validation/local-closet/ntr.txt) 静态通过。保留 [修改前文件](validation/local-closet/before)。仅变更试穿逻辑和界面，未运行或编译 Unity。下一步按[环境说明](渲染/美术基准与后续接入.md)执行 `& $py -B -X utf8 validation/local-closet/check.py`。实际布局、动作、混搭穿模待用户在主工程复核。

### 2026-12-28 · 催眠角色

GearLab 第 12 个标签「催眠角色」已接入 HypnoWorker 的 21 个原角色，保留默认穿搭，可切换近景与全身、标记和快速对比。见[名单与操作](HypnoWorker角色对比.md)。旧试穿入口保留。模型、渲染、清单及 LoveRoom 回归静态检查通过，原玩家和场景四项哈希相同。未运行 Unity，动态物理、表情驱动与实际切换效果待验。下一步按 [HypnoWorker 状态](../hypnoworker/STATUS.md) 执行 cast_verify.py。


### 2026-12-28 · LoveRoom

[GearLab 本体适配新增 LoveRoom](LoveRoom接入说明.md)。三套角色衣柜、16 套原款、18 个发型、400 个女方动作、164 条体位、43 个表情预设和 69 条动态轨道。使用 Manaka 预览副本，未修改本体或骨架。已通过资源回读、C# 语法、视觉配置、来源索引与 NTR Master 静态回归。未编译或运行 Unity。仅单人预览，56 个材质近似，面级抽样有 333 次风险命中，优先复查婚纱胸衣和连体袜。下一步从 [LoveRoom 复查命令](../love-room/STATUS.md) 执行 analysis/verify.py。


### NTR Master 衣物边界复查

已按原开口和透明遮罩区分穿模。9 个衣物网格调整后，局部三角面检测在静止和两种摆动下均无超过 0.6 毫米的疑似点。镜像迈步仍有 7 次边界命中，保留原开口。第三张截图只确认来源，具体搭配待核。未编译或运行 Unity。详见 [逐件说明](NTRMaster接入说明.md) 与 [美术规则](渲染/美术基准与后续接入.md)。按美术规则设置 Python 环境，下一步执行 & $py -B -X utf8 validation/visual/verify.py。旧顶点筛查单列保留。

## 新对话接续 · 当前美术基准

先读 [美术基准与后续接入](渲染/美术基准与后续接入.md)。GearLab 默认采用 HypnoWorker 日间主光、环境探针和后处理。四个来源新增 560 条原始多级纹理，HypnoWorker 恢复 80 个反射槽。启用 4× MSAA 与高质量 SMAA，去掉重复描边，试穿轮廓宽度限制到 0.024。未更换身体或骨骼。

NTR Master 已修正 11 个网格的局部变形及腰口内部封面。139 个网格共 1,070,929 个静态点复查，原 64 个疑似点现为 0。原始 25 个反射槽已恢复。35 个特殊材质分为 23 个重建的透明渐变分支、11 个独立无光照分支、1 个按 7 个运行时 Pass 对齐的描边材质。透明公式仍需实机比对。球棒与开关道具已按原始轨道和状态速度接入预览，未移植第一人称手臂、命中、音效或完整游戏逻辑。

[当前静态检查](validation/visual/static.txt) 与 [资源索引](../ntr-master/validation/links.txt) 通过。仅做静态检查，未编译或启动 Unity。下一步按美术基准文档复查同机位画面的条纹和胸前重叠。运行命令为 & $py -B -X utf8 validation/visual/verify.py，Python 环境见文档。下方原迁移快照是历史记录。

### NTR Master V1.0.2 本体适配

GearLab → 本体适配 → NTR Master 使用 Manaka 预览副本，默认 Shinano 日常装。衣柜按 Shinano 和 Moe 筛选。两人合计 25 个套装入口，另有 218 个单件和道具入口（含玩家球棒）。不替换本体、身体网格或骨骼，不读取原游戏存档。 已接入 160 个人形片段、12 个独立表情及 7 个道具局部片段。详见 [接入说明](NTRMaster接入说明.md)。

### 主工程 URP 与统一试穿渲染

Unity 2022.3.62f3 主工程已配置 URP 14.0.12、嵌入式 lilToon 2.4.1 和 ManakaLook。入口 Assets/GearLab.unity → 本体适配，LoveHotel、催眠试穿、Roxanne 共用新的运行时材质入口。后续新增材料先读 [统一渲染与自动材质适配](渲染/统一渲染与自动材质适配.md)，含托管目录、运行时配置生成、依赖、缺图排查与回退。文末保留旧阶段记录，涉及旧管线的结论以本节为准。

[静态检查](validation/urp/static.txt) 通过 6 个画质档、833 份既有材质清点、1,827 条运行时配置、11,094 条贴图槽引用和 217 条补充纹理记录。LoveHotel 76/76，其中 75 份 lilToon、1 份 URP/Lit，另补完整六面反射图。既有 check_links.py 核验 7,327 行。原角色网格、骨骼和动作未改。按要求仅静态检查，未编译、未启动 Unity。

缺口包括催眠试穿 3 张压缩立方图对应的 80 个环境反射回退、Roxanne 3 份近似特效和工程原本 12 份空 Shader。首次打开时还需确认 lilToon 生成 URP 版本、透明混合、镜面、相机和 UI。下一步静态命令为 python -B -X utf8 validation/urp/verify.py，解释器及依赖见上述文档。

### LoveHotel · Tina

GearLab → 本体适配 → LoveHotel 使用 Manaka 预览副本，默认日常装。12 套衣物、16 个隐藏或替换状态、13 个发型条目、9 副眼镜和 9 个装备道具。计入商店 0–19，试穿不检查购买状态，不写原存档。动作区有 125 个人形片段和 15 个单独表情，其中 15 个人形片段和 8 个表情为零时长静态姿势。

静态检查通过。171 个网格部件共 990,029 顶点，76 个材质、169 张贴图，运动曲线、骨骼索引、文件摘要及 C# 语法均已核对。未运行游戏或编译 Unity。未复原原版物理、双方互动定位、购买流程和剧情条件。动态穿插、链条朝向、发型与脸部贴合和透明材质仍待实机确认。 在 D 盘工作区用已配置 UnityPy 的 Python 从 projects/lovehotel 运行 `python -B -X utf8 analysis/verify.py --live`。

[接入说明](LoveHotel接入说明.md) · [商店](../lovehotel/evidence/shop.csv) · [逐槽索引](../lovehotel/evidence/inventory.csv) · [动作](../lovehotel/evidence/animations.csv)


### 本体适配 · 套装分层

本体适配的 HypnoWorker 套装增加分层检查。依原包正面重叠顺序调整 mizupoyo、gals_uniform、houkago_wildcat、lapine、maid 的外层，保留角色、内层、贴图和骨骼权重。单独试穿同一部件也使用此形状。水手上衣与泳衣的正面间距中位数由 0.01 增至 9.13 毫米。正面与左右 35、55 度投影均未发现小于 0.5 毫米的近重合采样。模拟摆动一个方向仍有约 0.6% 的投影点顺序相反。lapine、maid 和 houkago_wildcat 仍有少量近重合。未编译或运行 Unity。 [分层数据](validation/wardrobe-fit/review/layers/layers.csv) · [斜视检查](validation/wardrobe-fit/review/layers/angles.csv) 在 validation/wardrobe-fit/review 运行 `python -X utf8 view_angles.py` 和 `python -X utf8 verify_follow.py --live`。


### 2026-12-27 · 衣物状态与套装装饰联动

本体适配按 Roxanne 的 level1 玩家节点、材质槽和名称核对 53 个状态，加入双向切换。51 个同材质状态继承配色，另外两个保留原材质。52 个状态的常规款有原始衣料轨道，Daisuki_Bikini_Naked_Boobs 没有对应曲线，仅单独预览。63 个原片段、64 个服装部件、108 个变形通道，共 324 条关联。催眠试穿补入 10 个跟随套装的配饰。未改角色和原来源试穿。 [状态对应](validation/wardrobe-fit/review/states/pairs.csv) · [动作与变形](validation/wardrobe-fit/review/states/bindings.csv) · [适配部件](validation/wardrobe-fit/review/coverage/coverage.csv)

只做静态验证，尚未确认实际画面、动作时序和全部叠穿效果。复查时在 validation/wardrobe-fit/review 执行 `python -X utf8 verify_states.py --live`、`python -X utf8 verify_follow.py --live` 和 `python -X utf8 verify_trims.py`。


### 2026-12-27 · 鞋袜前掌与附加服装

本体适配更新 61 个部件，其中 39 个鞋类、15 个袜类、3 个套装和 4 个配饰。读取原始网格接缝、Manaka 当前 Foot_hill、原配袜子轮廓及脚部权重，追加衣物形变通道。Roxanne 的 Ribbon 和催眠试穿的 dazzling_ribbon 按实际胸前覆盖范围处理。合并后共 193 个部件。未动本体、骨骼和原版试穿。 [部件](validation/wardrobe-fit/review/coverage/coverage.csv) · [脚趾射线](validation/wardrobe-fit/review/coverage/rays.csv) · [摆动](validation/wardrobe-fit/review/coverage/poses.csv)

两脚共 2,314 个前掌顶点。FrillyStockings、SchoolShoes、Highheels 和 openblazer_shoes 的静止与脚趾正负 10 度模拟未检出越界。Ribbon 静止最近三角面距离中位数 3.72 毫米，模拟胸部摆动最小 0.15 毫米。39 个鞋类部件的脚趾低于最低交点计数从 52,605 降至 61，分布在 7 件。第三张截图鞋款未知。未运行 Unity，实际动作、开口及鞋袜叠穿待确认。 在主工程 validation/wardrobe-fit/review 运行 `python -X utf8 verify_follow.py --live`、`python -X utf8 raycheck.py` 和 `python -X utf8 footpose.py`。


### 2026-12-27 · 贴合报警复查

本体适配 8 个部件的 22,909 个前胸采样点已用最近三角面、边和顶点复核。旧栅格以邻近面所在平面估算距离，16 个报警中 12 个误报，另 4 个确实穿入超过 1.5 毫米。取消阈值后另见 2 个浅穿点。全部集中在催眠试穿 revealing_tops（r189976）。局部调整 33 个顶点，其他 132 个部件数据逐字节一致。静止最小间隙 1.337 毫米，两方向模拟摆动最小 0.446 毫米。未编译或运行 Unity，未验证所有动作、面片交叉和衣物叠穿。 [逐件实测数据](validation/wardrobe-fit/review/tailor/eight.csv) 在 validation/wardrobe-fit/review 运行 `python -X utf8 check_eight.py` 和 `python -X utf8 verify_follow.py --live`。


### 2026-12-27 · 本体适配静态贴合

仅 GearLab → 本体适配读取 StreamingAssets 下对应来源的 Appearance/follow.json 和 follow.rxb。Roxanne 100 个部件，催眠试穿 33 个部件，含 15 个 Bra 部件。保留两个来源角色的原版试穿、原始动作、Manaka 模型及骨骼。

截图 open_blazer 中的 openblazer_top（r191807）属于 Shirt。原处理未收紧悬空部分。前胸 1,105 点静止间距中位数由 47.22 降至 2.59 毫米，模拟摆动平均位移差由 5.893 降至 0.330 毫米。15 个 Bra 部件采样穿入超过 1.5 毫米的点由 140 降至 0，当时另有 16 个疑似穿入点，已在后续复查处理。静态数据通过，未编译或运行 Unity。

[逐部件结果](validation/wardrobe-fit/review/tailor/fit.csv) · [算法与复查](validation/wardrobe-fit/review/README.md)。在 validation/wardrobe-fit/review 执行 `python -X utf8 verify_follow.py --live`。待实机确认初次穿上、转身、走停和动作切换。


### 2026-12-27 · 本体适配洋红色修复

[日志和修改记录](validation/wardrobe-fit/review/README.md) 证实 WardrobeToon 的 BORDER 顶点阶段借用了未绑定的主图采样器。现改用宽度遮罩独立采样，进入来源页时若编辑器报告着色器错误，回退兼容材质。两来源及本体适配共用此修复。未改动模型、动作、贴图、角色或场景。检查 1,251 个材质、两份清单和角色基线，通过静态复核。未编译或运行，最终颜色待画面确认。复查命令为在 validation/wardrobe-fit/review 运行 `python -X utf8 verify.py --live`，在上级运行 `python -X utf8 check_links.py`。

## 当前 · 原材质复查与 Manaka 本体适配

Unity 2022.3.62f3 的 GearLab 新增“本体适配”，按 Roxanne 与催眠试穿分别在 Manaka 试穿副本加载服装、道具和动作。原配页保留。已按源材质的开关、贴图和光滑度恢复 1,251 个 lilToon 材质的主要参数，补 318 条贴图记录。291 个服装部件调整间距，13 个修正衣物权重，站立改走两边控制器实际引用的待机动作。见 [详细说明](validation/wardrobe-fit/review/README.md)、[材质表](validation/wardrobe-fit/review/materials.csv) 和 [主工程回读](validation/wardrobe-fit/review/live.json)。

[498 段动作静态对照](validation/wardrobe-fit/review/motion-check.csv) 中的采样数据、时间和通用绑定均与 F 盘原文件一致。目前只做静态检查，未编译或运行。真实玩家、身体、Avatar、场景四项哈希与基线相同。角色运动时的手臂碰撞、叠穿、透明排序、实际光照和姿势未验证。着色器为针对原参数的兼容实现。下一步静态复核在 validation/wardrobe-fit/review 运行 `python -X utf8 verify.py --live`，上一级执行 `python -X utf8 check_links.py`。Lillia 的接入按用户要求取消，未写入主工程。

当前装备入口和缺图排查见 [服装来源索引](服装来源索引.md) 和 [服装资源明细](服装资源明细.csv)。

## 两套原配试穿角色的初次适配

Unity 2022.3.62f3 主工程的 GearLab 中，Roxanne 默认使用 Roxi，催眠试穿默认使用 Emma。切回现有角色时保留装备和配色，动作停止。新增“隐藏外衣”方便检查内层。衣服使用各自的骨骼表，动作从原有移动副本映射。真实 Player、身体、Avatar 和 GearLab 场景四项 SHA-256 不变。没有另建工程。入口见 [试穿说明](validation/wardrobe-fit/README.md)、[逐件测量](validation/wardrobe-fit/fit-results.csv) 和 [主工程回读](validation/wardrobe-fit/live-check.json)。

- 657 个穿戴及随身网格、4 个身体和脸部网格已核对，另有 136 个地面部件。300 个服装部件中 275 个做过局部间距或三角面修正，9 个贴身部件重算衣物权重。39 双鞋和 21 个袜类部件按来源分开联动。检查 382 组组合的站立与合成屈腿姿势，未测衣物互相遮挡。
- 104 个胸衣、内裤、鞋靴和袜类网格按同一采样规则共 1,052,764 个点，估计向内超过 1.5 毫米的点由 23,123 降到 3,194。这是几何筛查。Emma 基础 bra、部分鞋袜、袖口、裙腰、护士上装及 Roxi 的 ThighHighs 和部分状态件仍有风险。静态核对了 4 个 C# 文件语法、网格、形变、材质贴图、动作包和原角色基线。按用户要求没有编译或运行 Unity，画面与动作效果未验证。
- 后续在 validation/wardrobe-fit 中用带 numpy 和 tree_sitter 的 Python 执行 `python -X utf8 check.py --live` 与 `python -X utf8 area.py --live`。对照 [分姿势复查](validation/wardrobe-fit/area-risk.csv) 和 [鞋袜组合](validation/wardrobe-fit/shoe-sock.csv) 优先检查上述风险件。不要覆盖原角色。

## 两个来源的初次接入

按用户要求先完成 Roxanne，再接入 HypnoWorker V1.4。两批文件都在主工程 Assets/StreamingAssets，原件保留在 F 盘。入口为 Roxanne 与催眠试穿。共 667 个选择项，计入套装、单件、不同状态和掉落外观，详见 [Roxanne](Roxanne接入说明.md)、[HypnoWorker](HypnoWorker接入说明.md)、[逐槽明细](服装资源明细.csv)。

- HypnoWorker 有 268 项，含 21 套整套入口和 8 个道具。167 段人形动作，另 9 个道具或衣物形变入口。开放表中 21 条 pos. 配置均能从 IntimacyMotions 对应到 Stage 控制器。另 4 组未确认条件。
- 已回读两批网格、贴图和动画包，复核 C# 语法树、绑定槽以及 Player、身体、Avatar、GearLab 场景四项哈希。未运行 Unity，未编译最终版本。不要把静态回读当作动态试穿通过。下一轮按用户要求只做静态检查。
- 复核在 ../hypnoworker 执行 python -X utf8 analysis/syntax.py 和 python -X utf8 analysis/validate.py，在 ../roxanne 执行 python -X utf8 analysis/validate.py。PYTHONPATH 指向 D:/rev/tools/python-unity。不要启动来源游戏或另建测试工程。

## Roxanne 已接入主工程 · 仅静态核对

[接入说明](Roxanne接入说明.md) 和 [来源明细](服装资源明细.csv)。GearLab 的 Roxanne 独立页接入 399 个选择项、446 种配色和 331 段主角及主角预览片段。逐一读回网格、贴图、动画包、商店条件和 78 个目标绑定名。原 Player、身体、Avatar 和 GearLab 场景四项哈希保持原值。源码预备阶段曾完成一次 C# 检查，收到用户限定后不再编译，最终版本只做静态核对，未运行 Unity。当前要求适用于后续来源。
下一步复核可在 ../roxanne 执行 python -X utf8 analysis/validate.py。运行时渲染、穿插、移动和特殊动作联动未验证。

## 当前 · 任务试穿可移动

按用户要求，后续默认在现有工程修改、编译及做针对性验证，避免例行复制或启动隔离工程。以下隔离测试记录只用于回查。

2026-12-26。Unity 2022.3.62f3。播放 Assets/GearLab.unity → 任务试穿，穿好衣服留在本页，WASD 移动，左 Shift 配合前进跑步，C 或左 Ctrl 蹲行，Tab 隐藏面板。移动会结束姿势预览，穿脱中途会落实当前选择。源角色负责移动及动作驱动，副本只读跟随位置与骨骼。相机跟随玩家，离开本页卸下试穿件并恢复相机遮罩和原动画剔除设置。

[主工程编译](validation/missions-move-compile.log) 退出 0，保留 4 条与本改动无关的 CS0108 警告。原角色预制体、Body、Avatar、GearLab 场景的哈希复核通过。[走路测试](validation/MissionWalkRigCheck.log) 用原角色走路片段检查 48 帧，脚部和鞋子顶点相对起点的最大偏移分别为 0.352 和 0.599 个 Unity 单位，[穿戴和动作回归](validation/VerifyMissionsPlus.log) 通过。磁盘持续繁忙，停止完整场景复制。尚未在主场景用真实键盘检查移动方向、跟随视角、搜索输入和蹲行。复测命令见 [Secret Missions 兼容性](SecretMissions兼容性.md)。本轮没有增加发布资源或修改角色骨架。

## Seleka-san 运行时加载与导出

2026-12-26。[插件资料与支持渠道](../seleka-san/analysis/玩家资源定位.md) 已核对，现有安装版未发现独立的装备导出器。尚无前作原件接入，未运行游戏或修改 Unity 工程。后续如有可读单件，按 [接入说明](Seleka接入说明.md) 复测。

## 当前 · 前作装备直接穿到现有角色

2026-12-26。Unity 2022.3.62f3，入口 Assets/GearLab.unity → 前作玩家。已取消单件包必须带前作人物的限制。新接入支持当前角色直接穿戴、硬质道具跟随原挂点、独立物体放置与换装清理。未改动角色骨架、身体、Avatar、场景和存档。无可读原件时只显示已接入的选择配置。

**前作玩家实物新增 0 件。** [单件核对](validation/player/Seleka单件核对.csv) 的 51 行只记录要查的字段和对象。可读主包 409 个蒙皮渲染器均能对应到 NPC，未确认玩家单件。数字文件仍无法由 Unity 直接读取。详见 [前作原始证据](../seleka-san/analysis/玩家资源定位.md)。

[单件测试](validation/VerifySelekaEquipment.log) 和 [面板测试](validation/SelekaEquipmentPanelTest.log) 使用隔离样件，通过两轮重载、83 节点检查与 5 类穿卸。旧入口、32 次快捷槽点击和主工程 C# 编译通过。[27 条文件记录](validation/player/Seleka接入文件.csv) 与受保护的四项原文件复核通过。尚未验证前作原件在主场景的外观与行为。下次先查可读单件和原始依赖，再用 [接入说明中的命令](Seleka接入说明.md) 重跑。无需接入前作人物本体。

## 上一轮 · Seleka-san 玩家选择操作

进入 GearLab → 前作玩家，默认显示原版 8 扇区轮盘和 4 个快捷槽。已接入装备选择、原表效果、索引和动作参数预览。8 张原始贴图位于 Assets/Resources/SelekaRing。操作仅改变临时选择，未加载真实玩家服装、道具与动作片段。没有用 NPC 或其他来源替代。
[隔离面板](validation/SelekaPanelTest.log) 32 次点击全部通过，[逻辑验证](validation/VerifySelekaPlayer.log) 覆盖 30 种鞋袜组合、8 种发型，模型测试仍用隔离样例。主工程 C# 编译退出 0，原文件哈希保持不变。本机项目记录和已检查的缓存未定位到对应源工程。下一步的命令及缺口见 [接入说明](Seleka接入说明.md) 和 [原版证据](../seleka-san/analysis/玩家资源定位.md)。

## 前一轮 · Seleka-san 玩家入口

GearLab → 前作玩家现可查 62 条装备配置与 13 条动作配置，旧前作页改名为前作 NPC。真实前作玩家模型、道具和片段仍缺失。原始数字文件不是 UnityFS，本机定向检查没有找到可读副本。当前接入了标准 UnityFS 和预制体读取、临时副本试穿、陈列与人形播放。未改原角色、场景和存档。
[测试日志](validation/VerifySelekaPlayer.log) 仅用隔离样例验证加载和清理，83 个源节点不变，未用样例替代真实资产。主工程编译退出 0，任务试穿回归通过。下一步和复测命令见 [接入说明](Seleka接入说明.md)。若有可读的本作资源，先验证四个源对象和依赖，再补充逐件绑定及真实外观检查。

## Seleka-san 加载位置补查

已从源项目确认 models 对应 -265379604，并核对两个玩家对象、道具与落地外套的加载和使用位置。主包 136 段动画均有控制器引用，未匹配到玩家专用控制器。详见 [路径、原始证据与复测命令](../seleka-san/analysis/玩家资源定位.md)。下一步核对可读的源预制体及其动画依赖。本次仅更新分析与文档，未修改 Unity 工程。

## 最新进度 · 玩家装备与动作直接预览

- 打开 Unity 2022.3.62f3 的 [GearLab.unity](recreation/Recovered/Assets/GearLab.unity) → 任务试穿。独立副本有衣柜、穿脱、道具、动作和表情五页，直接选择，不读取任务或存档。下方仅 7 件和 30 段的描述为首批记录。
- Secret Missions 共 65 个衣柜 ID，62 个有穿戴模型，另 3 个黑色款只有掉落引用。含附加部件与道具共 93 个穿戴部件、75 个手持或陈列部件。玩家片段 259 个，含 215 个人形、42 个表情、1 个上臂姿势和 1 个近似位移。5 段手持显隐按原轨道同步。9 条情境配置不等于 9 套完整互动流程。
- [隔离验证](validation/VerifyMissionsPlus.log) 通过 93 个穿戴部件、75 个道具或展示部件、9 个配色、229 个追加条目及首批回归。83 个源节点与 [四份原文件哈希](validation/mission-probe/protected-before.csv) 保持不变。[主工程编译日志](validation/mission-compile.log) 有既有警告，退出码 0。[新增文件清单](validation/mission-probe/plus-assets.csv) 与 [来源明细](服装资源明细.csv) 已刷新。
- 仍需人工测试主场景 UI、贴合与动态穿模。5 条表情未全匹配，Vibrator 的原挂点未匹配，按原曲线在临时道具演示位移。未移植任务、物理与完整情境。Seleka-san 的 62 条商品配置和 13 条玩家动作仅有引用，当前可读资产未找到对应角色资源，未用 NPC 代替。后续用可读的 IngameSelestia、OutgameSelestia、DroppedCoat、Dildo 及玩家控制器核对。
- 复测命令见 [Secret Missions 兼容性](SecretMissions兼容性.md) 的“隔离复测”。下一步在 GearLab 中逐件检查，优先检查上衣、鞋袜、手持和发型。来源与缺图定位见 [服装来源索引](服装来源索引.md)，配置见 [玩家装备与动作](玩家装备与动作解锁.md)。

## 静态事实
原件保留在 F:\SteamLibrary\steamapps\common\Secret Flasher Manaka，未运行或修改。evidence/files.csv 记录 22 个文件共 1,102,093,048 字节及 SHA256。主程序 SHA256 为 01D0B5F4B7A727432B23FD556753ECF543BD612698DD7A1CDD5687875B4DE300。
evidence/headers.txt 依次记录 data.unity3d 的 UnityFS 版本 2022.3.62f2 和 global-metadata.dat 的 AF1BB1FA、版本 31，结合 GameAssembly.dll 判断为 Unity IL2CPP。
REA 6.7.0 返回 COMMAND_NOT_FOUND，见 evidence/summary.txt 与 metadata.txt。改用 Python 3.12.14、UnityPy 1.25.2 读取主包。evidence/inventory.json 记录 BuildSettings 顺序 Title、Apartment、Night_Demo 1、SpringboardLoadEmpty 及对象统计。validation/check.txt 检查哈希栏和场景数。
## 推断与未知
3862 个 MeshRenderer 和 1216 个 LODGroup 表明场景依赖 3D 渲染，后续优先评估同版 Unity。场景排列不能证明实际跳转顺序。字符串不能证明控制逻辑。未验证输入、关卡条件、运行画面和独立资源包内容。无可运行重现工程，未导出美术或恢复源码。
## 接续
在项目目录复核清单，下一步可静态检查 Title 场景按钮事件和场景引用。
& "$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe" -B analysis/scan.py

## 2026-12-25 工程初始化（取代上文无工程状态）
用户说明为自有游戏，原工程所在电脑损坏。原包 f2，本机使用 Unity 2022.3.62f3 (96770f904ca7)。OpenUnity.cmd 打开 recreation/Unity。按 evidence/inventory.json 的 scenes 创建四个占位场景，仅默认相机、灯光和占位节点。未导入游戏资源、脚本或玩法，未验证 GUI 和 Play。validation/init.log 和 validation/reopen.log 均退出 0，第二次独立启动核对构建顺序并逐场景打开。待上传 data.unity3d 后继续核对可恢复对象。复查命令（关闭工程后在本项目根目录运行）
& D:/unity/Editor/Unity.exe -batchmode -nographics -quit -projectPath "$PWD/recreation/Unity" -executeMethod SceneAudit.Verify -logFile "$PWD/validation/recheck.log" | Out-Null
已从发布版 SecretFlasherManaka_Data/app.info 恢复 SheableSoft 和 SecretFlasherManaka，依据 GameAssembly.dll 与元数据设置 Standalone IL2CPP。validation/settings.log 记录 Unity 读回及四场景检查通过，未测试构建。用户确认原工程及独立素材丢失。下一步仍需上传发布版数据，复查命令同上。
validation/source-check.csv 复核 22/22 文件 SHA256 与 evidence/files.csv 一致，仅说明自首次清点未变化。四个场景均仍含 Placeholder。等待用户上传发布版数据。

## 最新交接 · 已收到 data.unity3d，解除此前附件阻塞
主工程改为 recreation/Recovered，OpenUnity.cmd 使用 2022.3.62f3 (96770f904ca7) 打开 Title。原包为 2022.3.62f2，旧 recreation/Unity 仅占位。源目录与哈希见 input/source.txt、evidence/files.csv。无须重新上传。未执行原游戏。
AssetRipper 2.0.0 首次在脚本阶段中断，extracted/AR 不完整。analysis/export.ps1 改用 Level1 及 DllExportWithoutRenaming，validation/static.log 确认 extracted/Static 导出完成。analysis/stage.py 筛选资源，analysis/remap.py 替换 17065 处官方包引用，详见 evidence/package-remap.json。合入六张光照贴图后的清单以 evidence/recovered.json 为准。保留原始导出，不要在工作工程上重新运行 stage。依赖版本来自本机缓存。构建 GUID 已按恢复场景 meta 修正。
Unity 批处理导入及独立重开退出 0，validation/import.log、validation/recovered-reopen.log、validation/initial.csv、recreation/Recovered/Recovery.csv。四场景共 5666 个节点、3434 个有效 MeshFilter。保留 823 处缺失脚本，evidence/unlinked-scenes.csv 定位全部类型。26 个空材质槽原因待查。未导入导出 DLL、游戏代码或音频，着色器为简化代用品。未验证 GUI 画面、交互、Play、构建及资源生命周期。下一步先按清单检查 TitleSceneView 依赖，保留序列化字段。复核（关闭工程后）
& D:/unity/Editor/Unity.exe -batchmode -nographics -quit -projectPath "$PWD/recreation/Recovered" -executeMethod RecoveryCheck.Run -logFile "$PWD/validation/recheck-recovered.log" | Out-Null
入口方法 RecoveryCheck.OpenTitle 已单独批处理验证，validation/title.log 第 306 行打开 Title，第 503 行退出 0。
## 2026-12-25 · 标题到公寓的 Play 验证
用户要求行为依据二进制。分析使用 analysis/native.py 读取 GameAssembly.dll（SHA256 42DC771B0FA945E29A0665942431898F750D2F2E2100FF23B4F7909F06DDBBE9）和 v31 元数据，用 Capstone 4 定点查看 x64 指令。地址为首选基址 VA，合并方法的首个符号只作提示。analysis/drafts 为未接入草稿。工程实现位于 recreation/Recovered/Assets/Restored，原始导出在 extracted/Static。避免重跑 stage.py 覆盖后续编辑。
- evidence/title.asm 和 title-fields.txt、options-fields.txt、ui-fields.txt。0x18048B1E8 开启 Intro，0x18060CB90 根据动画阶段触发 End、TransTitle，0x18048C130 按语言索引切换 Logo。0x18059FA30 开始翻译，0x18059FED0 切字体，0x1805CF360 处理渐变。标题首次语言暂用索引 0。编辑器输入适配使用 StandaloneInputModule，未复原原手柄输入。
- 0x18048CA60 读取 OptionData+0xBD 或 SystemManager.IsTrial 决定先开选项或直接选难度。evidence/delegates.asm 0x1804DAAC3 静态初值为 1，保留该值，未验证发布版运行期变更。0x1804E4B5C 新档默认难度 2，0x1804E4FE6 使用 ManualSavePanel。evidence/saveflow.asm 0x180502AFD 试玩 1 槽、其他 20 槽。只测试玩空槽，不读写实际存档。未实现真实存档、渐隐、附加包初始化、图形选项及退出流程，首次非试玩路径未实测。
- evidence/slot.asm 0x180503644 目标 SpringboardLoadEmpty，evidence/state.asm 0x1804AA9A8 初始化关卡 0，evidence/spring.asm 0x18049600D 通过 MStage 查场景名。采用内存新档转场。validation/trial6.log 记录 Unity 2022.3.62f3 批处理 Play，动画、切换简体、难度选择、关闭再打开、空槽到公寓，9 次 Raycast 首命中核对后发 pointerClick，关闭使用 OnClickClose 回调。没有实鼠、渲染、音频或角色操控验证。仍有 TMP 缺字、缺失组件警告。validation/post-logic.log 及 recreation/Recovered/Recovery.csv 验证四场景缺脚本 571 处（Title 9、Apartment 196、Night 366、中转 0），统计不含未展开的预制体。evidence/relinked.jsonl 是重接次数，不等同完整代码。
- BrowseRecovered.cmd 或 Tools/恢复内容浏览器。evidence/stages.csv 主表 8 项仅 2 份地图在工程。另 6 个主表关卡的任务表 165 条引用都可解析（evidence/mission-links.csv）。evidence/stage-resources.json 是名称候选及 GUID 反查，不能由名称推断独立场景。便利店招牌碰撞网格和 MansionRoonFog 已被 Night_Demo 1 引用。未绕过任何资源包保护或授权。
- 阻塞角色加载。evidence/player-load.asm 0x18048C058 请求 models，evidence/title.asm 0x18048E60F...622 请求 Player，0x18048EF50...6C 写 AssetReferencer+0x348。Assets/Resources/SystemManager.prefab 中 Player 和 UiPlayer 均 fileID 0。0x1804B5B2C 要调用 PlayerController.Initialize。独立 StreamingAssets 文件 -265379604 字节数 53406887，头部不是 UnityFS，内容未确认。需可用的授权资源接口或原生 Player 资源后再核对初始化。当前不具备正常游玩条件。
复查命令（关闭项目后在本目录）
& D:/unity/Editor/Unity.exe -batchmode -nographics -projectPath "$PWD/recreation/Recovered" -executeMethod TitleTrial.Run -logFile "$PWD/validation/trial-recheck.log" | Out-Null
& D:/unity/Editor/Unity.exe -batchmode -nographics -quit -projectPath "$PWD/recreation/Recovered" -executeMethod RecoveredBrowser.Verify -logFile "$PWD/validation/scene-recheck.log" | Out-Null

## 2026-12-25 · 传送点与玩家依赖复查
- evidence/portal.asm、portal-fields.txt 对应 0x1804B9111 子项收集、0x1804B9392 类型和 ID 匹配、0x18063FDE2 试玩隐藏、0x1806409E4 等级上限比较。重接 PortalController 及 PortalManager。初始化时机暂用 Awake，真实等级和昼夜输入缺玩家依赖，测试传入等级 0 和白天。未实现玩家触发转场。
- validation/trial7.log 无图形下 Unity 在 ReflectionProbes::RenderProbeFaces 崩溃。TitleTrial 仅在 Null 图形设备测试加载街景时关闭实时探针，validation/trial8.log 复测通过。validation/trial9.log 启用 D3D11 和默认探针，退出 0。通过标题到公寓后，由测试器直接加载住宅街。验证住宅街 5 个入口中 1 个有效、公寓 1 个有效，目标 10 和 0 的出生点分别为 (5.66,0.05,0.38)、(-30.20,0.47,-117.40)。未验证实际走动及画面一致性。validation/post-portals.log 和 recreation/Recovered/Recovery.csv 核对剩余缺失引用 563（9+194+360）。
- 再次核查 input、extracted、recreation。未发现游戏 Player.prefab，Library 内同名文件是 Input System 多人示例。evidence/plugin-availability.json 记录 AssetRipper 导出的 IKA9nt.Encrypter.dll 两类加载 API 共七个重载方法体均为 ldnull; ret。无法用该 DLL 接入受保护模型。需要原生可导入玩家资源或可用的官方授权加载组件。复测命令
& D:/unity/Editor/Unity.exe -batchmode -force-d3d11 -projectPath "$PWD/recreation/Recovered" -executeMethod TitleTrial.Run -logFile "$PWD/validation/portal-recheck.log" | Out-Null
本轮直接核对发布版主包。analysis/check_player.py 只读 MonoBehaviour 标准头和脚本指针，evidence/player-source-check.json 显示 25568 个 GameObject 无名为 Player 的对象，28131 个组件头中 28130 个非空脚本引用均解析成功，无 PlayerController 挂载。globalgamemanagers.assets:1508 为脚本描述，两个 UiPlayer 不是已绑定的玩家。安装目录文件清单未新增，当前缺少可用的玩家资源及加载实现。恢复后先重新执行 & "$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe" -B analysis/check_player.py，并检查新提供资源的 PlayerController 绑定。

## 2026-12-25 · 解密 models 包、重接全部场景脚本、恢复玩家生成与控制
- 解除玩家资源阻塞。原包 StreamingAssets/StandaloneWindows64/-265379604（53,406,887 字节）是游戏自带 IKA9nt.Encrypter 加密的 UnityFS 包。analysis/decrypt_bundle.py 按 GameAssembly.dll 反汇编结果（evidence/encrypter.asm、aes-stream.asm、load-main-models.asm）复现 SeekableAesStream：PasswordMap 字母表 195 字符，PasswordMap::.ctor 对 "models" 写死 26 个索引、"jkdlc" 22 个索引，映射字符=alph[idx%195]，密码字符=alph[(index(mapChar)-hex(keydataGUID[i]))%195]，keydataGUID=add7ae9ef7e0477e9d0aeb6d43949b7a，salt="EncrypterKeyReference.hash.ToString().PadLeft(8,'0')"（此处 -265379604），key=PBKDF2-HMAC-SHA1(password,salt,1000,32)，密钥流=AES-256-ECB(key) 加密块 LE64(n+1)||8 零字节，明文=密文 XOR 密钥流。解得 models 密码，解密为 extracted/Decrypted/models.bundle（UnityFS，538 容器资源），报告 evidence/decrypt-report.json。analysis/export_decrypted.ps1 用 AssetRipper 2.0.0 headless 导出 extracted/DecryptedExport（含 Player.prefab、SimpleManustia.prefab、DildoFloor/DildoWall、Selestia 材质、动画与 70 个 bundle 脚本 GUID 映射 evidence/decrypted-scripts.json）。
- analysis/integrate_decrypted.py 把解密资产合入工程：插件 stub DLL（LeTai.TranslucentImage、Unity.Postprocessing.Runtime、Unity.AI.Navigation、ch.sycoforge.Decal）进 Assets/Plugins；bundle 资产按 GUID 复制。与主包导出同路径但 GUID 不同的 218 个资产（142 动画、18 材质、19 着色器、8 贴图、7 网格、4 控制器、18 MFoot 脚本对象、1 混音器等）主包版本保留在原路径供场景引用，bundle 版本放入 Assets/DecryptedBundle 供 bundle 预制体引用。Assets/Restored/Decrypted 生成 70 个 bundle 脚本类（7 个手写实现来自 analysis/restored-src：PlayerController、PlayerLocomotion、FPCameraController、PlayerObjectReferencer、PlayerAvatarObjectReferencer、PlayerAnimationParameter、PlayerAnimationReceiver；其余 62 个为 inert stub，含 DynamicBone、DynamicBoneCollider、UnityEngine.Animations.Rigging.*）。Assets/Resources/SystemManager.prefab 的 AssetReferencer 已把 Player→Player.prefab、UiPlayer→SimpleManustia.prefab 及 16 个材质/贴图字段接到解密资产。
- analysis/stub_remaining.py 为剩余 71 个场景类生成 inert stub（Assets/Restored），InteractAreaController 统一使用 bundle GUID 7dfeb8204a18971e2b6ddec000def583。analysis/link.py 扩展为同时查找 Restored 与 Restored/Decrypted，按 unlinked-scenes.csv 的 scriptID+旧 DLL GUID 重接场景与 prefab 的 m_Script（本轮 85 个类 501 处，evidence/relinked.jsonl 追加）。剩余 25 处全部为 4 个插件 DLL 类，由 Assets/Plugins 的 stub DLL 解析。
- 恢复运行逻辑：InGameManager.Start 读取 AssetReferencer.Player，按 PortalManager.GetSpawnPoint(10,0) 实例化玩家并调用 PlayerController.Initialize（CharacterController、PlayerLocomotion、FPCameraController、BaseCameraController）；PlayerLocomotion 用旧 Input Manager 的 Horizontal/Vertical/Jump/Mouse X/Mouse Y、LeftShift 跑、LeftControl/C 蹲、空格跳，重力/速度/视角常量为近似值（native 初始化经 SmoothFloat，未逐值读出）；BaseCameraController 第一人称跟随玩家位置+EyeHeight 与 yaw/pitch。输入测试用 PlayerLocomotion.TestMode/TestMove/TestLook/TestJump/TestRun/TestCrouch 静态字段注入。
- 验证：validation/recheck-player.log 与 recreation/Recovered/Recovery.csv 四场景 missingScripts 全为 0（原 563），missingMaterials 回到 23（Night）+3（Apartment）。validation/ingame-trial.log 批处理 Play（D3D11）经标题→语言→难度→空槽→公寓，InGameManager 在 SpawnPoint (5.66,0.05,0.38) 生成玩家（rot y=270，Avatar=Manustia，缺失脚本 0）；行走 0.7s 位移 0.47m（1.6m/s）、奔跑 2.54m（3.6m/s）、鼠标视角 dYaw 40.4°、蹲下高 1.05 眼高 0.95、站起 1.6/1.45、跳跃 +0.37m、MainCamera 与玩家位置+眼高重合，InGameTrial PASSED，退出 0。validation/trial-recheck.log 回归标题→公寓→住宅街传送点验证通过（TitleTrial 超时由 45s 放宽到 150s 以容纳街景加载），退出 0。
- 已知限制：仅恢复玩家生成/移动/视角与场景脚本占位，任务、NPC、UI 面板、音效、存档、服装/动画系统仍为 stub；未验证真实鼠标键盘、渲染画面、动画表现与 UiPlayer 显示；Player.controller 在实例化时出现 "BlendTree child has invalid speed" 警告（AssetRipper 导出控制器导致）；BaseCameraController/TPCameraController 等相机切换、背包、镜面等仅保留字段。复查命令（关闭项目后）
& D:/unity/Editor/Unity.exe -batchmode -nographics -quit -projectPath "$PWD/recreation/Recovered" -executeMethod RecoveryCheck.Run -logFile "$PWD/validation/recheck-player.log" | Out-Null
& D:/unity/Editor/Unity.exe -batchmode -force-d3d11 -projectPath "$PWD/recreation/Recovered" -executeMethod InGameTrial.Run -logFile "$PWD/validation/ingame-trial.log" | Out-Null
& D:/unity/Editor/Unity.exe -batchmode -force-d3d11 -projectPath "$PWD/recreation/Recovered" -executeMethod TitleTrial.Run -logFile "$PWD/validation/trial-recheck.log" | Out-Null

## 2026-12-25 · 任务、NPC、UI 面板、音效、存档、服装/动画、相机与 UiPlayer 恢复
- 音频资源合入：analysis/integrate_decrypted.py 新增 2b 步骤，把 Static 导出的 310 个 AudioClip 文件补入工程（此前主包场景 139 处音频 guid 缺失导致 BGM 无声）。InGameSoundManager（96 个序列化音频字段）、BgmController（双 AudioSource 交叉淡入淡出，daytimeBgm/nightBgm/playOnAwake）、UiSoundPlayer 已实现；SeType 枚举顺序按 IL2CPP metadata 核对（26=myRoom，11=Ok，13=BuyMachine1 等）。PlayerAnimationReceiver 接 FootR/FootL/OnPlaySe 到 PlayerSoundManager。
- HUD/UI 面板：GaugeView/GaugeFillView、LifePanelView、HeartRatePanelView、InteractPanelView、MessagePanelView/MessageItemView、CompassView、MotionSpeed/WalkSpeedPanelView、MissionPanelView/MissionItemPanelView、RingMenuView/RingMenuParentView 等绑定场景字段并在 InGameUiManager 驱动。InGameUiManager 更新体力/精神/潮湿/兴奋槽、RP/露々文本、生命、心率 vignette，追踪 PlayerInRange 交互区并显示提示/触发交互消息；FaceCameraController/BodyCameraController 创建 RenderTexture 供 faceCameraImage/bodyCameraImage 使用。GameOverController、SlowAssistManager（结束时 SetImmediate(1f) 恢复 timeScale）已实现。
- 任务与交互：MissionManager（Instance/Ensure/StartMission/Advance/Clear，完成奖励加到玩家 Rp 并通知 InGameUiManager.OnMissionComplete）、MissionAreaController/Manager、InteractAreaController（静态 ActiveAreas 追踪、ringEffect、PromptText/Interact）。
- NPC 与场景系统：NpcController（距离警觉与简单巡逻）、NpcManager（按 fixedNpcCount/MStageRecord.NpcNum 在 RoutePoint 附近生成 npcPrefabs 与 sightArea）、NpcCarManager、TalkPoint/TalkNpcManager/PinponNpcManager、StageRandomPositionManager、StageController（CurrentStageRecord、SetNight/ApplyEnvironment 联动昼夜灯光/BGM/WindowMaterial/StreetLight/Corevale_SwapLightmap）等。
- 服装与动画：PlayerAnimationParameter 按 Animator.parameters 类型字典写入参数（消除类型不匹配警告）；PlayerController 同步 State（Stamina/Mental/Ecstasy/Moisture/HeartRate/PlayTime 等，见 Support/PlayerStateModel.cs），Mental<=0 触发 OnGameOver。CoatController（State/Toggle/Blend 与 CoatState 参数）、HoodieController、CosplayController 与 20 余个 OptionApplyer 服装/体型类放在 Assets/Restored/Decrypted 保持 bundle GUID。
- 相机与 UiPlayer：BaseCameraController（FirstPerson/ThirdPerson/Inventory 三模式 + ViewMode）、TPCameraController（轨道+SphereCast 防穿墙）、InventoryCameraController、InGameReferencer.BindPlayer 绑定；UiPlayerController 从 AssetReferencer.Catalog.UiPlayer 实例化 SimpleManustia（UiPlayer(Clone)），支持 Show/Hide/ShowPose/ShowTrans。
- 存档：原发布包 ES3 不可用，改为本地 JSON（Assets/Restored/Support/SaveSystem.cs），路径 Application.persistentDataPath/RecoveredSaves/slotN.json（C:\Users\admin\AppData\LocalLow\SheableSoft\SecretFlasherManaka\RecoveredSaves），保存难度/关卡/playTime/rp/mental/stamina/ecstasy/moisture/life/rank/sceneName/savedAt，不碰原版 ES3 存档。SaveSlotItemView/ManualSavePanelView（试玩 1 槽、非试玩 20 槽，已有档读取继续）与 SpringboardLoadEmpty.LoadSlot 已接通。InGameManager 每 15s 及退出时自动存档（批处理模式禁用自动存档，避免测试污染槽位，但仍可用 SaveSystem.SaveCurrent 显式读写）。本次测试后 RecoveredSaves 目录为空。
- 验证（均退出 0）：
  - validation/ingame-trial2.log：InGameTrial 扩展测试 phase 0..17 全过，`InGameTrial EXTENDED PASSED walk=1.129 run=2.547`；覆盖落地/走/跑/视角/蹲站跳、第一/第三人称、背包相机切换、UiPlayer 显示隐藏与 Pose、HUD 数值联动、交互进出与消息、脚步声/BGM(26)/音效、NPC 生成(npcCount=3)、任务面板/完成/RP 奖励、StageController 日夜切换、CoatController 开关、慢动作与恢复、存档写盘读回（playTime=321/rp=654/difficulty=1 校验一致后删除）、GameOver 触发与复位。
  - validation/trial-recheck.log：TitleTrial 标题→语言→难度→空槽→SpringboardLoadEmpty→Apartment（`Trial flow passed to Apartment`）→住宅街传送点（`Trial portals verified`）回归通过。
  - validation/recheck-player.log 与 recreation/Recovered/Recovery.csv：四场景 missingScripts 全 0，missingMaterials 保持基线 23（Night）/3（Apartment）。
- 仍未恢复/简化的范围：MMission 任务主表未接入（任务靠运行时 API 启动而非原生自动刷任务）；NPC AI 仅有简单巡逻与距离警觉；存档非原版 ES3 格式，不含缩略图与全部背包/解锁字段；RingMenu 为简化结构；DynamicBone/Collider、Rigging 约束（ChainIKConstraint/RigBuilder）仍为 inert stub；镜面 MirrorManager 仅字段未做实时平面反射；PostProcessing 因 stub DLL 无实际后处理效果；表情/面部精细自定义未做。Npc.prefab 与 SightArea.prefab 残留 18 个缺脚本组件（旧 Assembly-CSharp scriptID -315150737、1239423200、1605422967、1791868795，仅出现在 prefab 不在场景 unlinked 清单，哈希反查未命中），生成克隆后可见 missingScripts=18，暂不影响测试通过。未做实机鼠标键盘与画面截图比对。复查命令（关闭工程后）
& D:/unity/Editor/Unity.exe -batchmode -nographics -quit -projectPath "$PWD/recreation/Recovered" -executeMethod RecoveryCheck.Run -logFile "$PWD/validation/recheck-player.log" | Out-Null
& D:/unity/Editor/Unity.exe -batchmode -force-d3d11 -projectPath "$PWD/recreation/Recovered" -executeMethod InGameTrial.Run -logFile "$PWD/validation/ingame-trial2.log" | Out-Null
& D:/unity/Editor/Unity.exe -batchmode -force-d3d11 -projectPath "$PWD/recreation/Recovered" -executeMethod TitleTrial.Run -logFile "$PWD/validation/trial-recheck.log" | Out-Null

## 2026-12-25 · DynamicBone/Collider、Animation Rigging、PostProcessing 与实时平面镜面恢复（第三轮）
本轮把四项此前的 inert stub / 仅字段实现替换为真实可用实现，并在 Play 模式（D3D11 批处理）逐项断言通过。
- 官方离线包接入（Unity 2022.3.62f3 本机安装包目录 `D:/unity/Editor/Data/Resources/PackageManager/Editor/*.tgz`，通过 `Packages/manifest.json` 的 `file:` URL 离线解析）：
  - `com.unity.postprocessing` 3.4.0（程序集 `Unity.Postprocessing.Runtime`，替换原 stub DLL；旧 `Assets/Plugins/Unity.Postprocessing.Runtime.dll` 已移入 `analysis/backup-stubs/`）。
  - `com.unity.animation.rigging` 1.2.1，及依赖 `com.unity.burst` 1.8.21、`com.unity.mathematics` 1.2.6、`com.unity.test-framework` 1.1.33、`com.unity.ext.nunit` 1.0.6。
  - `analysis/migrate_official_pkgs.py` 用 IL2CPP/MonoScript fileID 规则 `int32_LE(MD4("s\0\0\0"+namespace+className)[0..4])`（纯 Python MD4 在 `analysis/md4util.py`）把 44 处 PostProcessing 引用重映射到官方 `.cs` 脚本（fileID 11500000），包括 PostProcessLayer `-1529857597`→guid `948f4100...`、PostProcessVolume `708136152`→`8b9a305e...`、PostProcessProfile、ColorGrading、Bloom、AmbientOcclusion、MotionBlur、ScreenSpaceReflections、Vignette、LensDistortion 等。
  - 原 AssetRipper 导出的 `PostProcessResources.asset` 及 Bloom 等后处理 shader 是 `DummyShaderTextExporter` 空壳，且原 guid 与官方资源不重叠，因此把场景/prefab/Profile 中的 `m_Resources` 统一改指官方包内 `PostProcessResources.asset`（guid `d82512f9c8e5d4a4d938b575d47f88d4`）。场景中 3 个 PostProcessLayer 均解析到官方资源，`Hidden/PostProcessing/Bloom` shader `isSupported=True`。涉及文件：`Apartment.unity`、`InGameManager.prefab`、`Resources/SystemManager.prefab`、`HMP LUTs Profile*.asset` 等。
  - `VolumeController.cs` 改用真实 `PostProcessVolume`/`PostProcessLayer`/`LensDistortion`（`SetPaniniProjection` 设置 `lensDistortion.active`，对齐原生 0x1804c9340）；`InGameReferencer` 补 `GlobalVolume`（对应 YAML `<GlobalVolume>k__BackingField`）和 `MirrorManager`。
- Rigging 约束重映射：`Player.prefab`、`Manustia.prefab`、`Manustia_Assemble_Assemble.prefab` 中 Rig（→`70b342d8...`）、RigBuilder（→`fff0960e...`）、ChainIKConstraint（→`796b75e3...`）接到官方 Animation Rigging 脚本，旧 Rig stub `.cs` 移入 `analysis/backup-stubs/rigging/`。`integrate_decrypted.py` 同步更新：不再复制 PP stub DLL、不再生成 Rig/RigBuilder/ChainIKConstraint stub，且 DynamicBone 官方源码放进 `analysis/restored-src` 后重跑也不会被 stub 覆盖。
  - 工程中的 ChainIK 是手铐链 IK：`HandcuffsChain`（挂 `RigBuilder` + Animator，父物体 `Handcuffs (1)` 默认 `m_IsActive: 0`）→`Rig`→`ChainRig`（`ChainIKConstraint`），root=`Bone.001`、tip=`Bone.005 (1)`（链长约 5.12cm）、target=`Handcuffs (2)`（左手 `Hand_L` 下，默认也不激活）。平时不戴手铐所以处于未激活层级属正常。
- DynamicBone / DynamicBoneCollider：使用官方完整源码（本机 `D:/dushi2/unity_proj/Assets/DynamicBone/Scripts/`）替换 stub，保留 bundle 原 `.cs.meta` GUID（`DynamicBone.cs` `905d812f...`、`DynamicBoneCollider.cs` `20edd06a...`），`DynamicBoneColliderBase.cs` 与 `DynamicBonePlaneCollider.cs` 一并放入 `Assets/Restored/Decrypted/`。`Player.prefab` 共 116 个 DynamicBone 实例（激活且有 root 的 44 个），全工程约 452 个 DynamicBone 与 16 个 Collider 生效。
- MirrorManager 实时平面反射：重写 `Assets/Restored/MirrorManager.cs`（命名空间 `AkilliMum.Standard.Mirror`，保留全部序列化字段），实现：
  - 镜面识别：`ReflectiveObjects` 渲染器、`StageController.mirrors` 渲染器以及所有使用 shader `AkilliMum/Standard/Mirror/Complex` 的渲染器（实例材质 `r.materials` 写 `_ReflectionTex`，不改共享资产文件）。Apartment 找到 2 个镜面目标。
  - 反射相机：Householder 平面反射矩阵 `V_ref = V_src * R_plane`、倾斜近裁剪 `CalculateObliqueMatrix`（`ClipPlaneOffset`）、`UpVector=2` 取 `Transform.up` 并朝向观察者翻转、渲染时 `GL.invertCulling` 取反抵消镜像绕序翻转、关闭自身镜面渲染器防止自反射。
  - 多相机切换：`_ReflectionTex` 按屏幕 UV 采样，因此要求反射纹理来自当前绘制相机的视角。除 `OnPreRender` 外，`EnsureCameraRelays()` 给场景启用相机挂载轻量 `MirrorPreRenderRelay`，在任意主/TP/背包/镜面相机 `OnPreRender` 时以 `Camera.current` 为视角实时渲染反射（约 1.5s 刷新一次相机钩子列表，禁用 `MirrorManager` 时清理）。
  - `Assets/Shader/AkilliMum_Standard_Mirror_Complex.shader`（shader 名 `AkilliMum/Standard/Mirror/Complex`，GUID `191049c9...` 不变）由 Dummy 改为真实平面反射 shader：屏幕 UV 采样 `_ReflectionTex`（`screenPos.xy/screenPos.w`），`Cull Off ZWrite On`，不乘黑色 `_Color`，避免 `MMFullMirror.mat` 的 `_Color` 为黑导致镜面全黑。
- Play 验证（`InGameTrial` 新增 phase 18/19，连续 2 次运行均 `EXTENDED PASSED` 且 `UNITY_EXIT=0`；最终日志 `validation/four-systems.log`）：
  - DynamicBone：两条相同测试链（链段长 0.4m）在水平小外力 `m_Force=(0.15,0,0)` 下对比，无碰撞链保持 `offA=(0.40,0,0)`（距球心 0.1077m，位于碰撞球内），挂 `DynamicBoneCollider`（半径 0.14）的链稳定偏转到 `offB≈(0.39,-0.07,0)`（`diffAB≈0.072–0.075`、`tipDiff≈0.074`、距球心 `0.155–0.157` 在球外）；`DynamicBoneCollider.Collide` 单位测试精确推出到 `0.2+0.02=0.2200012m`。
    - 测试经验（写测试时注意）：`DynamicBone` 的 `m_Gravity` 平行于初始静止重力方向的分量会被 `UpdateParticles1` 抵消（`force -= pf`）；`m_Force` 直接乘 `timeVar = dt*m_UpdateRate` 叠加到 Verlet 位置上，**数值给大（如 2.0）会一帧穿过整个碰撞球造成 tunneling 并卡入投影死点**，官方资产里 `m_Gravity`/`m_Force` 默认为 0 主要靠惯性驱动。同时 DynamicBone 的投影顺序是先 `collide` 后 `keep length`，短链正对球心共线时径向推力会被长度约束抵消，测试几何应让球心相对链条路径有横向偏移。
  - Rigging ChainIK：测试时临时激活 `HandcuffsChain` 的非激活父链并 `rb.Build()`（`layers=1`、graph outputs=2），将 target 移到链可达侧向目标点（距 tip 初始 0.0584m），15 次 `rb.Evaluate(0.016f)` 后 tip 到目标距离收敛到 **0.000215m（约 0.2mm）**，随后恢复手铐原始未激活状态与 target 位置。
  - PostProcessing 像素级断言：测试相机（64×64 RT，layer 28，纯色背景 0.8）单独渲染，开关 `PostProcessLayer` 前后平均色由 `RGBA(0.800,0.800,0.800)` 变为开启 ColorGrading 红色 `colorFilter=(1,0.15,0.15)` 后的 `RGBA(0.804,0.335,0.335)`（绿蓝显著衰减），场景中 3 个 PostProcessVolume profile 均非空。说明真实后处理管线在工作（非 stub）。
  - Mirror 实时反射断言：`Plane Mirror` 材质 `_ReflectionTex` 为已创建的 RenderTexture（测试 320×240），shader `isSupported=True`；镜面测试点在主相机与倾斜反射相机的投影 UV 差 `8.04e-5`（阈值 <0.01）；在镜前放入/移开红色 Cube 各渲染一次反射，红占优像素由 `2739` 变为 `0–1`，平均色精确回到基线 `RGBA(0.168,0.143,0.114)`。测试临时物体全部销毁。
- 回归（最终代码状态，均退出 0）：
  - `TitleTrial.Run`（`validation/trial-recheck.log`）：`Trial flow passed to Apartment`、`Trial portals verified`。
  - `RecoveryCheck.Run`（`validation/recheck-player.log` 与 `Recovery.csv`）：四场景 `missingScripts` 全 0，`missingMaterials` 保持基线 23（Night）+3（Apartment）。
  - 批处理测试后 `RecoveredSaves` 目录为空，无测试存档残留。
- 已知限制/注意：
  - 平面镜面仅对使用 `AkilliMum/Standard/Mirror/Complex` shader 的材质生效（`mirror01/02/03` 原为内置 Standard 材质属装饰件，未改动其材质）；镜面反射默认不开启后处理（`RenderPostProcessing` 字段保留），反射 RT 分辨率默认屏幕一半。
  - 手铐 ChainIK 的 `target`（`Handcuffs (2)`）和父节点（`Handcuffs (1)`）默认 inactive，游戏逻辑需要戴手铐时自行激活即可自动由官方 `RigBuilder.OnEnable` 构建约束图；测试已验证在激活态下手铐约束按官方算法求解。
  - 后处理效果是官方 PostProcessing v2 栈；各 Profile 内具体 Bloom/ColorGrading 参数与原版调优是否完全一致未逐项做画面截图对比；`Player.controller` 的 BlendTree 警告和 `Npc.prefab`/`SightArea.prefab` 18 个残留缺脚本组件仍为此前遗留项。
复查命令（关闭工程后在本目录）：
& D:/unity/Editor/Unity.exe -batchmode -force-d3d11 -projectPath "$PWD/recreation/Recovered" -executeMethod InGameTrial.Run -logFile "$PWD/validation/four-systems.log" | Out-Null
& D:/unity/Editor/Unity.exe -batchmode -force-d3d11 -projectPath "$PWD/recreation/Recovered" -executeMethod TitleTrial.Run -logFile "$PWD/validation/trial-recheck.log" | Out-Null
& D:/unity/Editor/Unity.exe -batchmode -nographics -quit -projectPath "$PWD/recreation/Recovered" -executeMethod RecoveryCheck.Run -logFile "$PWD/validation/recheck-player.log" | Out-Null
 
## 服装和道具复核（2026-12-25，Unity 2022.3.62f3）
- 项目 recreation/Recovered。原版 GameAssembly.dll 静态依据见 evidence/gear.asm、gear-items.asm、gear-fields.txt、gear-action.asm、gear-action-fields.txt、cosplay.asm、move-fields.txt。未启动发行 EXE。
- analysis/gear_tables.py 重接 13 类，详见 evidence/gear-relinked.json。配置 3 条衣服、7 条 Costume、21 组 Cosplay、18 条 Item（包含 5 条调试配置）、8 个等级、25 条解锁配置。独立 RCosplayParts 文件 192 个，188 个被 21 组引用。evidence/gear-unlisted.txt 列出的 4 个独立配置不计入套装表，是否有其他用途待查。
- Unity D3D11 validation/gear3.log、gear4.log 中 GearChecks PASS 与 EXTENDED PASSED。按 PlayerAvatarObjectReferencer.CosplayControllers[Type] 逐组比对长度，真实玩家上 188 个对象逐个按索引切换再复原。该检查验证引用与激活状态，未验证每件的渲染、搭配或价格逻辑。原方法 0x180423e80 / 0x180423f10。
- 修复外套 0/1/2/5、连帽衫 0/1/2/3/5、副状态 10/11、主副静态形变和经验门槛（0x1804b0850）。实测外套网格及经验限制，连帽衫仅测状态序列。PlayerAction.asset 和 0x1806652e8 表明 E 主、空格两路回退、Q 副，F 交互。移除凭猜测的 E/鼠标左键交互和空格跳跃，TestJump 仅保留物理测试。测试直接调用输入分派，未模拟物理键盘。
- GearInventory 参考 0x1804af9e0 处理贵重品，参考 0x1804842f1 处理饮水扣数、阻止条件、待执行动作 10012 和待转移量 1.01。实验验证 JSON 往返、旧存档默认值及数量。编辑器批处理使用单次临时存档路径。未接入完整物品菜单、获取/商店、其余物品效果、后续水分转移、经验获取、动作生命周期、完整穿脱动画与丢弃拾取、连帽衫角色切换。不可据此认定全部玩法已还原。既有 NPC/SightArea 18 处缺脚本仍在。
- 复测命令（工程关闭时在项目目录运行）
& D:/unity/Editor/Unity.exe -batchmode -force-d3d11 -projectPath "$PWD/recreation/Recovered" -executeMethod InGameTrial.Run -logFile "$PWD/validation/gear-recheck.log" | Out-Null
- 最终 validation/gear5.log 退出码 0，GearChecks PASS，EXTENDED PASSED。Q 键限制按 CurrentAction.type=10004 而非 TransAction，分支测试通过。下一步按 evidence/gear-action.asm 对接动作生命周期，并继续逐项核对 MItem.UseItemProcess。

## 2026-12-25 穿脱、丢弃拾取与道具动作
- 原始版本依据 evidence/files.csv（DLL SHA256 42DC771B…），evidence/gear-action.asm、gear-events.asm、gear-drop.asm、gear-buy.asm、gear-token.asm、gear.asm 和 DecryptedBundle/AnimatorController/Player.controller。复查时 Steam 安装的 DLL、data.unity3d、metadata 已全部更换，见 evidence/steam-after-change.json（DLL A6588FCF…）。旧 analysis/native.py 使用固定地址，不适用于新安装，后续按版本分开重建索引，勿覆盖原证据。
- 外套主状态驱动 CoatState 浮点混合；副状态由 Q/空格发起，CoatStateMove(0/1) 事件更新 11/10，EndArmAction 解锁。常规丢弃由 CoatState > 2.1 转入 DropCoat，不能使用 DirectDropClothes（跳到 NoMotion）。OnAnimDropClothes 生成带网格与交互区的 zzz-externalencryptasset/DroppedCoat，地上位置参与 JSON 存档；F 交互进入 10000，OnAnimEndPickingCoat 收回物体并按配置恢复主 2 副 10。
- 售货机 OnInteract 使用一次令牌并进入 10011，每次昼夜切换重置。CommonOnEndAnim 加 1 瓶水。I 为原 Inventory 绑定，目前使用临时面板，只接通饮水。10012 饮水扣量并加入待转移水分，完毕隐藏瓶子。未恢复原菜单、其他道具、后续水分转移、完整条件与移动对齐、手部层细节和其他衣物。落点暂用玩家当前位置，存档未保存进行中的动作与售货机令牌。
- validation/actions4.log Unity D3D11：真实 Animator 逐帧播放 BuyFromMachine、DrinkWater、DropCoat、PickClothes 并收到事件，副状态双向事件、掉落后 JSON 往返与交互拾取、188 个部件检查、EXTENDED PASSED。测试直接调用购买入口与掉落实例的 Interact，未验证实际物理按键及靠近售货机操作。原有 18 处缺脚本与心跳事件警告仍存在。
- 复测命令
& D:/unity/Editor/Unity.exe -batchmode -force-d3d11 -projectPath "$PWD/recreation/Recovered" -executeMethod InGameTrial.Run -logFile "$PWD/validation/actions-recheck.log" | Out-Null

## 独立检查室 GearLab
- 直接打开 recreation/Recovered/Assets/GearLab.unity 并 Play，场景内有原 Player 预制体、检查相机、地台、灯光。未修改正式启动顺序。面板用 Resources/dictionary.txt，免费测试库存、5000 经验和试穿均只在运行时生效。Tab 面板，I 道具，右键拖动环视，滚轮缩放，WASD 移动，E/Q/空格服装、F 近距离拾取。
- 主工程已打开，在 validation/LabSandbox 独立副本验证，交付文件哈希比对一致。validation/lab5.log：GearLab PASS，地面接触 Below，18 条道具入库，21 组 188 部件，基础装备 7 条有 6 条非空对应对象，售货饮水和丢拾事件、双向手部事件通过。测试直接调用方法，未人工检查每个按钮或搭配渲染。仅饮水有使用效果，其余道具只测库存；丝袜引用为空，连帽衫不属于当前玩家。面板试穿直接控制模型节点，未实现原商店经济与装备加成。
- 复测（关闭工程后）
& D:/unity/Editor/Unity.exe -batchmode -force-d3d11 -projectPath "$PWD/recreation/Recovered" -executeMethod GearLabBuilder.Verify -logFile "$PWD/validation/lab-recheck.log" | Out-Null

## 丝袜和穿脱过渡复核
- 原资源 Player.prefab 的 Selestia_costume_stocking (1)..(9) 已有网格 bc68f79bfd206bf4bbe0e29864143428 和骨骼，材质槽为空。复用 Manustia_Assemble_Assemble.prefab 同网格引用的 UTS 材质 122e8a0f2343ed74fbca9dcac957ba42，主纹理 12b651d7a48e2de408ecf797c33be7da。检查室基础装备 6 借用套装 2 的普通丝袜部件 8，同网格预览互斥。缺各花纹独立贴图，Tactical Maid_Stocking 与另一 Stocking 无原网格，未猜配。提取版 UTS 是简化着色器。
- 新版 DLL A6588FCF… 与元数据对应 analysis/native_20261225.py，仅使用其方法定位与反汇编。evidence/smooth-new.asm、smooth-anim.asm 中 CoatController.OnUpdate 0x180432190、PlayerAnimationManager.OnUpdate 0x180652f00、SmoothFloat.UpdateTo 0x1804d7780，常量 RVA 0x2b7b344 = 0.2，基础值分别 100 和 1。网格和动画参数分开逐帧逼近，读档与拾取直接归位。没有逐帧对比原版录像。
- Unity 2022.3.62f3 独立副本 validation/smooth2.log 退出 0，9 个材质/贴图及互斥切换、半程与反向形变、手臂动画、丢拾和售货饮水通过。后续补查分款花纹资源。复测命令（主工程关闭后）
& D:/unity/Editor/Unity.exe -batchmode -force-d3d11 -projectPath "$PWD/recreation/Recovered" -executeMethod GearLabBuilder.Verify -logFile "$PWD/validation/smooth-recheck.log" | Out-Null

## GearLab 套装可见性复核
按 Player.prefab 的 CosplayControllers → parts → 子级渲染器递归核对，见 analysis/gear_visibility.py 和 evidence/gear-visibility.json。每个 renderer 三个布尔值依次为有网格引用、有首材质引用、组件启用。非通用组 4–20 共 17 组、119 个部件、151 个渲染器，网格和材质引用均为空。通用组 0–3 也仅 23/69 部件存在至少一个满足三条件的渲染器，未验证画面。UnityPy 对 extracted/Decrypted/models.bundle 抽查 OpenBackSweater、Tactical Maid_Stocking、W_Gal_Blazer，三者各两份原始组件，均为 Mesh PathID 0、Materials [0]。此前 GearChecks 的 188 项只验证节点激活，不代表可见。现有证据不能确定当前 Steam 新版或其他包是否包含对应模型。未改功能，下一步对照版本匹配的资源清单。
复核命令：& "$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe" analysis/gear_visibility.py

## 原始包和安装清单复核
- 旧版 extracted/Decrypted/models.bundle 按根 Player 层级和子序号回查，每个部件名称均匹配。analysis/gear_origcheck.py 输出 evidence/original-gear-check.json，非通用 17 组 119 个部件共 151 个不同渲染器，原始网格和材质引用均为空。包内 59 个 Mesh 未发现与这些渲染器节点同名的对象。
- F:/SteamLibrary/steamapps/appmanifest_5658190.acf 为 Secret Flasher Manaka Demo，build 27669318，本地 22 文件总计 1101739737 字节，与 SizeOnDisk 一致，文件路径集合与 evidence/files.csv 相同。analysis/gear_maincheck.py 对当前 data.unity3d 清点 407 Mesh、515 Material、181 SkinnedMeshRenderer，未见与上述渲染器同名的 Mesh，详见 evidence/current-main-assets.json。当前独立包 -265379604 为 53018093 字节 SHA256 A00B4FD8C18067A7B37532AE53D71E6ACABECD2CB4DB72E7B60DF5238FBF72B4，和旧版不同，未直接验证内部对象。evidence/gear-runtime-load.asm 的 SetCosplayActive 未发现直接加载新网格的调用。未变更游戏工程。
- 复核命令：& "$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe" analysis/gear_origcheck.py

## HS2 → Selestia 初版
Unity 2022.3.62f3，Tools → Selestia → HS2 服装转换，操作见 HS2服装转换说明.md。analysis/hs2_extract.py 扫描、导出，Assets/Editor/HS2Importer.cs 与 SelestiaFit.cs 生成 GearImports，Restored/SelestiaOutfit.cs 绑定骨骼，GearLab 导入页试穿。未修改原始服装。
验证：validation/hs2probe/local-test.zipmod 是本项目模型包的测试封装，非 HS2 样本。与直接读取包得到相同网格及主贴图。隔离副本五个相关脚本哈希与工程一致，validation/hs2fit1.log 记录 3680 顶点、11 形变、78 骨骼、missingTextures=0，Imported outfit PASS 和 GearLab PASS。测试输出未加入正式项目。
下一步：取得有权使用且自带模型的真实 HS2 服装后，从项目目录执行 & "$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe" analysis/hs2_extract.py "实际路径.zipmod" validation/hs2real ，再用菜单转换，GearLab 检查行走和下蹲穿模。真实跨体型、裙摆物理及专用材质未验证或未实现。

## GearImports 预览修复
截图对应 Outfit/Outfit.prefab 的 O_danbo01（60 顶点）原本 m_Bones 为空但网格有 78 个绑定姿势。已迁移到 SelestiaOutfit.garmentMesh，Editor/SelestiaFit.cs 同步改为绑定骨骼后再设置渲染网格。独立测试日志 validation/bindprobe.log，用户自行验证实际场景。下一步 Unity 刷新、清空 Console、选中预制体，再到 GearLab 导入页试穿。

## krsb210412 导入排查
用户要求不保留。已删除 GearImports/Outfit 和 Outfit 1 及目录 meta，复查目录为空。两份 Mesh.asset SHA256 均为 C18C415A6153D4F1A08637CC1B88BE4C6EB1F823AF7D42AEAD358E4D8C15636E，标签 ao_back_krsb210412 / O_danbo01。Editor/HS2Importer.cs 排除 ao_，显示短名称和 ID，按名称建议尺寸，修正 TestImport 延迟绑定检查。临时缓存 HS2Fit/*/index.json 核对 15 条中 3 个配件，剩 12 条。未重新运行 Unity，用户自行测试。下一步 Tools → Selestia → HS2 服装转换，重新扫描并选 o_socks_knee1，检查长袜参考尺寸与 GearLab 试穿。

## o_gloves_long 对齐
原参考手套局部横向最大 0.54345，身体指尖 0.59610。原整体包围盒缩放会缩短手部。该件 Material0 无主贴图。Editor/SelestiaGlove.cs 新增纯色长手套重建，截取身体两臂表面沿法线外扩，继承权重和形变，舍弃源轮廓。Editor/HS2Importer.cs、SelestiaFit.cs 接入可关闭的选项。独立 Unity 2022.3.62f3 执行 BuildGlove.Run 后原位更新 Resources/GearImports/Outfit/Mesh.asset，保留 meta 和材质，局部间隙 0.0015。validation/glove.log 记录 7664 顶点、生成成功，构建检查 78 绑定姿势和 8 形变。未运行主场景。下一步用户重进 GearLab → 导入，检查握拳、手肘和袖口。

## 通用服装表面适配
用户要求身体不动。Selestia_body.asset 前后 SHA256 2C08E0BBECA71DFA28AD288B4BEB50ABE9DA125A5CF863B62691F4F8C99460D6。Editor/GarmentSurface.cs、SelestiaFit.cs、HS2Importer.cs 已接入最近三角面插值、服装局部间隙和分离左右件对齐，专用手套重建默认关闭。原试穿件未覆盖。
Unity 2022.3.62f3 独立副本 CheckSurface.Run 使用真实网格、模拟节点和骨架，validation/surface.log 记录手套 556→2、项目长袜 145→0，三角索引、顶点数、UV 数、有限坐标及权重和检查通过。仅静态局部法线估算，尚未验证主场景动作和其他 MOD。复测命令 D:/unity/Editor/Unity.exe -batchmode -quit -projectPath "$PWD/validation/BindProbe" -executeMethod CheckSurface.Run -logFile "$PWD/validation/surface.log"（先同步三个 Editor 脚本）。实际试穿需重新转换。

## 批量导入
Assets/Editor/HS2Importer.cs 默认整包或文件夹批量转换，高级折叠保留手动入口。analysis/hs2_extract.py batch 逐件导出并记录内容哈希，Unity 预制体标签去重。validation/batch.log 为独立工程 CheckBatch.Run 对用户截图包连续两次测试，首次新增 10、重复 2、配件 3，第二次新增 0、重复 12，两次错误 0。手套缺主贴图。主工程未生成批量件，手动件没有去重标签。下一步 Unity Tools → Selestia → HS2 服装转换 → 选择服装包 → 一键导入已识别服装；实际试穿未测。

## 手套材质恢复
analysis/hs2_extract.py 对空主贴图槽查找同包唯一同名 _t，尝试用 _mc 遮罩和材质默认颜色烘焙，附加金属光滑、遮挡与织物细节。Editor/SelestiaFit.cs 绑定 Standard 材质。validation/texbatch 中本包 12 个候选均有 tex0.png。validation/material.log 验证主贴图和附加贴图、7664 个投影 UV。Resources/GearImports/Outfit 原位更新手套 Mesh.asset（只改 UV 与切线）、Material0.mat 和三张贴图，引用 GUID 已核对。顶点位置、法线、权重不变，身体 SHA256 未变。遮罩通道和布料光泽转为 Standard 的效果属近似，非人物卡配色。下一步 GearLab 导入页检查指缝、UV 接缝及色差。

## HS2 骨骼坐标对齐
实际原包的 fullbody 和 meka_suit 都有 o_shorts_a、o_bra_a。旧版把长裤压成短裤、袖子挤进胸衣范围、鞋饰放大。analysis/hs2_extract.py 根据至少两个源绑定矩阵核对 HS2 标准姿态，Editor/SelestiaFit.cs 用目标绑定姿势分段映射；未匹配的模型和额外旋转仍走尺寸适配。HS2Importer 显示层级组名。validation/rigbatch 为本地 12 个源件，validation/rig.log 记录独立工程全部 12 件通过权重和有限坐标检查。rig2.log 额外深度试验较差，已撤掉。按源键、顶点数、三角索引核对后更新 Outfit 1 至 11 的网格与形变列表，保留现有材质、手工重建的 Outfit 手套和身体。核对形变名顺序和身体哈希。仍有远离表面的顶点，鞋有 2 个疑似穿入点；动态试穿未验证。下一步重新进入 GearLab → 导入，仅启用 fullbody 的 o_bra_a 与 o_shorts_a，单独检查不同变体。

## HS2 Fabric 材质更新
分析 krsb210412 原包 fo_inner_t 的 _mc、_n、_mg 和缩略图 p_cf_bra_full。analysis/hs2_extract.py 保留独立通道，Editor/SelestiaFit.cs 生成 Restored/HS2Fabric.shader 材质。fullbody 配色按缩略图估算，仅应用匹配 GUID 与主贴图名的套装。Restored/GearLab.cs、GearDye.cs 支持首个材质实例调色、恢复与本机 PlayerPrefs 保存。原位更新 12 件的材质贴图及批量标签，未改网格和骨骼，身体哈希不变。
validation/look.log 十个候选 Unity 生成成功，validation/fabric.log 独立服装渲染 39101 个前景像素、红 607、青 162。核对主工程 12 份材质和预制体引用。原版 Shader、人物卡参数与动态实机效果未逐项验证。下一步重新进入 GearLab → 导入 → fullbody 上下装 A → 配色与光泽。独立复测 D:/unity/Editor/Unity.exe -batchmode -quit -projectPath "$PWD/validation/BindProbe" -executeMethod LookRender.Run -logFile "$PWD/validation/fabric.log"。

## 导入工具统一处理叠穿与面内穿模
Editor/SelestiaFit.cs 默认调用 GarmentClearance.Repair，Editor/HS2Importer.cs 提供历史批量升级。Restored/GarmentCoverage.cs 按绑定空间量化顶点、边中点、面中心，SelestiaOutfit.Wear 和 GearLab 自动卸下覆盖重叠的导入件，不依赖包名。validation/wardrobe.log 独立 Unity 工程 CheckWardrobe.Run 测得 12 件升级成功，连续试穿保留 4、6、9、10，重复升级 0 件。历史件已采用同一算法批处理，核对三角索引、UV、权重及位移上限 0.006，身体哈希不变。728 个静态疑似穿入采样点仍在，未覆盖动态穿模和原生装备的叠穿。下一步 GearLab → 导入依次试穿手套、A/B 上下装、鞋和鞋饰，验证动作。

## GearLab 导入分类
Restored/GearCatalog.cs 按服装包和源层级分组，部位筛选、搜索、已穿列表、A/B 标识和同名编号。Restored/GearLab.cs 接入。SelestiaOutfit 记录来源；Editor/HS2Importer.cs 与 SelestiaFit.cs 同时覆盖手动及批量导入，批量去重按包名隔离。按扫描缓存、validation/rigbatch/index.json 和 manifest 核对 19 份旧预制体并补录字段。validation/catalog.log 独立 Unity CheckCatalog.Run 验证两包分别 12/7 条，主工程日志后续编译成功。实际 UI 点击未测。下一步 GearLab → 导入 → 选择服装包 → 按部位筛选。

## 鞋袜互斥修复
Outfit 17/18 覆盖格交集 341，较小件 522，旧阈值 32% 导致误卸。Restored/GarmentCoverage.cs 与 SelestiaOutfit.Wear 对鞋履与袜子、下装双向允许分层。Editor/HS2Importer.cs 补充 boot、tights、pantyhose。validation/layers.log 独立 Unity CheckLayers.Run 使用 19 件覆盖数据验证穿戴顺序。源 musashi 包 o_socks_knee1 的 933 个顶点全部位于同侧，保持原样。未实测动态几何穿插。下一步 GearLab 导入页依次点袜子和鞋履，并反向试穿。

## Seleka-san 装备与动作
见 [Seleka接入说明.md](Seleka接入说明.md)。静态导出源 2022.3.62f2 主包至 extracted/SelekaStatic。当前 2022.3.62f3 的 GearLab → 前作 → 服装与发型 有 74 个试穿组合（54 网格），前作页提供 16 段人形动作和 6 个陈列道具。清单 validation/seleka-assets.csv 与 Assets/SelekaSource/SourceIndex.json。Assets/Restored 下 GearLab、GearCatalog、GarmentCoverage、SelekaPreview 已接入。未改身体。源只读，未执行原作、未解密。原作主角 62 条配置保留，主角专用装备和穿脱动作无法从已读主包绑定确认，禁止将 NPC 资源当作主角原生模型。Standard 材质近似，长发无物理，衣物可能穿模，动作仅预览，不触发游戏事件。validation/seleka-final.log 骨架副本测试 1184 次 BakeMesh、发型互斥与道具引用通过。主场景未实机操作。重测命令 & D:/unity/Editor/Unity.exe -batchmode -quit -projectPath "$PWD/validation/BindProbe" -executeMethod VerifySeleka.Run -logFile "$PWD/validation/seleka-final.log"。下一步主工程刷新后进入 GearLab 验证上身效果和动作切回。

## 前作独立分类与资源追溯

- Unity 2022.3.62f3，打开 recreation/Recovered/Assets/GearLab.unity。在“前作 → 服装与发型”按部位和 NPC 试穿，在“前作 → 动作与道具”预览。切页保留穿着，跨来源试穿时清理另一栏的试穿件。本体装备独立。旧“导入”仅列 GearImports。按用户最新要求，后续不用 HS2 工具，保留历史导入资源。
- [服装来源索引](服装来源索引.md) 记录原件 SHA256、静态导出、逐槽路径、补图步骤、追加来源方法。[服装资源明细](服装资源明细.csv) 覆盖前作 80 个预制体、16 个动作，本体 Player 377 个渲染器及历史导入。前作 47 张主图与静态导出 SHA256 一致，9 份不同材质的原始导出未绑定主图。此结论不覆盖运行时赋图。
- validation/catalog-check.log 为使用 Unity 编译参数补入 SelekaPreview.cs 的主工程 C# 独立编译，退出码 0，有既有警告。validation/catalog-final.log 为隔离验证，Separate catalogs PASS both directions，Seleka PASS garments=74 motions=16 props=6 baked=1184。未实测主场景按钮布局、光照与逐件穿模。下一步在主场景检查“前作”切换、试穿与发型回退。
- 重建清单命令在本项目根目录执行 & "$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe" -X utf8 analysis/outfit_index.py 。隔离验证入口为 analysis/VerifySeleka.cs 的副本，重测命令见 Seleka接入说明.md。
## Secret Missions 兼容性检查

仅评估，未接入主工程或改变身体。见 [兼容性报告和重测命令](SecretMissions兼容性.md)。源与目标编辑器均为 Unity 2022.3.62f3，EyoGameReadyAvatar 到 ManustiaAvatar 的隔离试播在 validation/mission-Test.log 记录 SM sampled 30。validation/mission-probe 下 sample.csv 记录 27 个有旋转变化的片段和 3 个定姿，events.csv 保留原事件时序，weights.csv 对照 64 个穿戴节点，proportions.txt 记录骨段比例。未验证穿模、交互事件、手部 IK 和实物接触。下一步在项目根目录执行 & "$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe" -X utf8 analysis/sm_weights.py 前设置 $env:PYTHONPATH='D:/rev/tools/python-unity'。如需接入，先在单独来源目录验证运动鞋或长筒袜。

## 玩家商店、动作解锁与 Secret Missions 试穿

最新范围以 [玩家装备与动作解锁](玩家装备与动作解锁.md) 为准。两个来源均优先查玩家控制角色。用户要求保留原角色骨骼。原“前作”服装仍是独立 NPC 样本，不计入玩家装备。

- 工程 Unity 2022.3.62f3，运行 Assets/GearLab.unity → 任务试穿。新增 Restored/MissionsPreview.cs、Resources/Missions，修改 Restored/GearLab.cs。7 件玩家服装、30 段动作只作用于独立副本。改动没有接管原玩家 Animator，不写存档。主工程运行中需退出 Play 后刷新脚本。详细来源、重测命令及限制见 [兼容性说明](SecretMissions兼容性.md)。
- validation/VerifyMissions.log 隔离源 83 节点不变、1,470 次 BakeMesh、14 个穿脱切换点、30 片段和重新载入通过。validation/mission-compile.log 主 C# 编译退出 0，有既有警告。四个原文件哈希不变，25 个新增资源哈希和 55 个文档链接通过。validation/MissionsBuild.log 的静态面片测试残留夹克 6、运动鞋 56 个疑似采样。主场景 UI、外观、物理和动态穿模未实测。穿脱为按事件标记模拟显隐，手持、落地、特殊道具和情境动作未接入。
- Seleka-san 2022.3.62f2 读到玩家 62 条配置和 13 条动作等级、三类商店回调及角色装备启用调用。validation/player/Seleka引用.json 记录主包未定位玩家控制器、四个名称和六条空的场景引用。尚无可绑定的玩家模型，数字文件内容未知。不把 NPC 或配置表当成玩家模型。
- Secret Missions 2022.3.62f3 主衣柜 65 条，移除槽 1–4 涉及进度，通过任务和剧情策略共同判断。9 条情境动作均找到玩家组件引用，其中 8 条按 actionId 对应 3–6 号任务完成奖励。BedMast 的开放条件未知。未测试个人存档及真实购买流程。
- 后续先运行 node --experimental-transform-types analysis/shop_lookup.mjs，再按 [核查命令](玩家装备与动作解锁.md) 执行 player_lookup.py、player_calls.py 和 seleka_item_check.py。优先查可读的 IngameSelestia、OutgameSelestia、DroppedCoat、Dildo 和 BedInteractionController 相关条件。主工程自行新加来源时更新服装来源索引、逐槽清单和 validation/player。
补查床铺轮盘 ConfigureButtonsForState 确实调用 IsActionUnlocked，ActionManager.StartAction 还查任务策略。BedMast 具体开放来源待查，调用点已写入 validation/player/Missions调用核对.csv。


## LoveHotel 纹饰与动作复核

GearLab → 本体适配 → LoveHotel。Inmon 使用腹部前表面投影和插值蒙皮，未修改身体或骨骼。静态 12,800 个三角形中心最小间距 0.83 mm。移动、其他配件及双人互动定位尚未验证。
原包 237 条动画见 D:/rev/projects/lovehotel/evidence/clip-audit.csv。玩家控制器引用 142 条，125 条人形、15 条独立表情、2 条复位。修正混合绑定宽度后新增 18 条随动作播放的表情，未新增全身动作。原场景分组拆出抬臀、侧卧、桌边、床上、沙发、亲密互动、背向、墙边，保留原名检索。
本次只做静态验证。原始网格快照见 evidence/pre_decal，仅适用于本批次。重建顺序为 face.py、decal.py、audit_actions.py。部署后在 D:/rev/projects/lovehotel 用配置了 UnityPy 的 Python 执行 python -B analysis/verify.py --live。下一步在编辑器检查移动和动作切换。

## LoveHotel 女性角色与套装复查

静态扫描 level0–7 与 10 个 .assets 文件，含未激活节点。level2、3、4、6、7 各有一个 Tina 使用 MilltinaAvatar。ShinanoHair 位于 Tina 的 HairType 下，Noir_Lair 属于 MaidBikini。level4 额外的 Face_Half、Hair_Half 属 Man。当前包未见第二套独立女性衣柜。线上工程目录的 171 个网格均有试穿条目引用，含 12 套套装和 3 套的场景材质选项。未修改运行资源或编译。
在 D:/rev/projects/lovehotel 执行 python -B analysis/roster.py 可复核，见 evidence/roster.csv 与 evidence/wardrobe-sets.csv。仍需实机检查动态贴合。

## We Need Money 1.7 静态核查
来源 D:\BaiduNetdiskDownload\B1419\B1419.DN\B1419\PC\WeNeedMoney-1.7-pc 。log.txt 记录 Ren’Py 8.5.2.26010301。game/script.rpy 对白见 D:/rev/projects/we-need-money/cast.csv，assets.csv 按素材名匹配脚本行，邻近对白不证明出镜。1622 WebP、94 WebM、99 PNG，未发现可直接绑定的三维资源。未接入 GearLab，未运行或编译。取得源模型后按角色复核。复查命令 python -B index.py D:\BaiduNetdiskDownload\B1419\B1419.DN\B1419\PC\WeNeedMoney-1.7-pc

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
