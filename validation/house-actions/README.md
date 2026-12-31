# GearLab 住宅移动与动作

[日常](panel-0.png) · [交流](panel-1.png) · [穿搭示例](panel-2.png) · [UI 预制体](../../recreation/Recovered/Assets/Resources/GearActionMenu.prefab) · [住宅预制体](../../recreation/Recovered/Assets/ManakaRendering/GearLabHouse.prefab)

[情趣](panel-3.png) · [全部动作](panel-4.png) · [表情](panel-5.png)

GearLab 仅显示「本体适配」。进入、重置和重新启用时自动打开该页。I 键显示当前面板并保留搭配，Tab 切换显隐。若加载失败，可在原处重新载入。旧页面代码和资源保留，统一由 GearLab.cs 中的 ShowLegacyPages 控制。

六张图是基于预制体坐标和实际图标的离线布局预览。穿搭示例列出本体适配支持的开合按钮，实际按穿戴状态显示。[入口与动作检查](local-only.txt) · [视觉和资源校验](local-visual.txt)

## 操作与边界

| 操作 | 效果 |
|---|---|
| F7、F6 | 进出住宅、切换室内站位。进入时记住检查室位置，退出恢复位置、朝向、碰撞参数和视场 |
| WASD、Shift、C | 相对镜头行走、跑、蹲下。角色转向移动方向，跟随玩家姿势后在可见角色上采样 Roxanne 的 WalkFwdSexy_KD_Fix、Run、Crouch_Walk 或 Crouch_Idle。按实际水平速度推进步态，受阻时不原地走 |
| F | 靠近可操作的门、座椅、床或可拾取的外套时，在括号内显示目标名称，例如「按 F 互动（客厅沙发）」。离开范围、打开动作面板或在衣柜中输入时隐藏提示条。坐下或躺下后可再次按 F 或移动退出 |
| E、Esc | 开关动作面板、关闭面板。面板关闭时 Esc 停止预览动作。输入衣柜搜索词时保留键盘焦点 |
| 鼠标、1 至 8 | 滚轮、拖动列表或拖滚动条连续浏览。默认全部来源，可按来源和分类筛选，数字键对应卡片角标。面板中的 Space 停止动作 |
| Tab、右键、滚轮 | 隐藏检查面板、环绕、缩放 |

[角色移动](../../recreation/Recovered/Assets/Restored/PlayerLocomotion.cs)的控制分支仅作用于 GearLab。正常游戏保留原来的 E 键。住宅只在进入和换房时定位，两层均使用室内预制体的碰撞面。第 2 层供镜头查询，物理接触限于第 6 层 Player。室内临时停用原检查室地面，台阶高度 0.18125 米，角色跨步上限 0.235 米。[日式推拉门](../house-doors/README.md)收入墙内，玩家站在门口时不能关门，F6 可直接切换房间。

[互动控制](../../recreation/Recovered/Assets/Restored/GearLabActions.cs)读取 [家具挂点](../../recreation/Recovered/Assets/ManakaRendering/GearFurnitureSpot.cs)，按楼层、水平半径、遮挡和最近距离选择。4 把餐椅、2 个沙发座、1 把书房椅、1 个次卧凳和 3 张床共 11 处。坐姿复用 Roxanne 的 SitStoolLoop，躺姿复用 LoveRoom 的 Sleeping Girl。对齐采样姿势的骨盆位置及朝向，临时移动显示根节点，碰撞体保留在可站立的接近点。退出恢复。当前直接进入循环姿势，没有单独制作落座和起身过渡。

日常与交流复用 HypnoWorker 的 16 条 Gesture 片段。预制体记录原路径，复用已打开的来源包。穿搭沿用本体适配的 Roxanne 夹克和浴巾开合状态。普通迁移外衣采用整理动作 FlauntCoat 配合原外衣显隐，54% 时刻为预览选定的切换点，保留装备状态。没有改动商店、解锁、存档或 NPC 配置。

## 动作和表情读取

下文的 592 条建议是菜单制作时的候选数。当前播放优先使用动作曲线和控制器状态对应表情，剩余才查建议。实际覆盖见[动作与表情同步](../motion-manager/README.md)。

[目录制作](library.py)从五份玩家 catalog.json 读取 1,694 条动画及 60 条可见局部轨道。Secret Missions 另取 184 条补充动作、16 条穿搭互动与 42 条表情，排除其他角色分组。E 面板共 1,996 条。来源清单、门槛与存档均不变。只播放玩家通道，不自动生成对手或场景。

### 本体适配中的任务动作

在「本体适配 → 动作」按来源选「任务试穿」或搜索 Missions。这里的 200 条与 E 面板共用 GearActionMenu 预制体的记录和 Perform 播放路径，沿用当前角色、发型、搭配和动作时钟。42 条独立表情沿用 E 面板的表情层。旧的任务试穿页面保持隐藏。

补充动作按 slot 读取 MissionsPlus/ExtraClips，穿搭互动按片段名读取 Missions/Motions。198 条含人形绑定，另两条复用右上臂局部姿势和道具相对位移。16 条穿搭互动仅播放动作，不替换混搭衣物，不执行另 7 件任务服装的 14 条穿脱标记。动作不提供原场景物件的自动定位或原游戏事件。

手机 PL922 与手持物 PL3196 复用右手绑定，PL3388 复用单一髋部权重并移动道具自己的变换。沿用资产中的相对 Z 位移，原路径缺失，绝对位置未确认。停止、走动或换动作时停用临时道具。没有运行时烘焙网格。角色骨骼和存档均未修改。

[逐条资源与状态](mission-local.csv) · [动画包和道具检查](mission-local.txt) · [状态转移](local-motion.txt) · [静态检查脚本](mission-local.py)。未编译或运行 Unity，道具与当前服装的实际接触、不同体型下的姿态和动态切换仍需实机复核。

[表情层](../../recreation/Recovered/Assets/Restored/GearLabFaces.cs)提供 183 条独立记录，包含恢复动作表情。282 条身体动作保留原面部曲线。592 条缺少配套曲线的动作根据明确的名字或阶段建议表情，属于本项目匹配。其余保持角色本身的表情。手动表情在身体动作上层按同名通道覆盖，按恢复、停止或换动作后解除。原衣柜有配套曲线时沿用原采样。跨来源与手动选择按预制体索引读取 GearMotion/MenuFaces.bytes 中对应片段的 30 Hz 通道，重复区间共享数据。原配脸的通道可能与本体不全相同，缺失的通道不写。未修改角色骨骼。

## 物理与衣料

本体适配页已增加[穿衣时的移动姿势约束](../chest-follow/README.md)。原玩家继续执行 DynamicBone，副本在步态采样之后统一处理胸区摆幅，身体与所有可见衣层共享最终姿势。

原 Player.prefab 的 Breast_L 和 Breast_R 各有启用的 DynamicBone，权重 1、更新频率 50、阻尼 0.085。沿用原组件，GearLab 在其 LateUpdate 后将姿势同步到试穿副本。HypnoWorker 和 Roxanne 的原配映射包含这两条链。未改原角色层级、绑定姿势、动态骨参数或骨骼资源。

[衣摆导入](../../recreation/Recovered/Assets/Restored/SourceWardrobeBake.cs)对上衣、裙子、外套和连体款的下摆做软权重，跳过独立动作、开合控制及无自由边的网格。846 条候选记录包含多模式和共享来源，实际通道数还取决于网格高度和离身距离。沿用原版开口和透明遮罩，不改原始顶点及权重。[运行时响应](../../recreation/Recovered/Assets/Restored/SourceWardrobePhysics.cs)根据髋部加速度、速度和角速度计算一组阻尼弹簧，再设置各衣片的转动和拖曳通道。瞬移重置，步长不超过 0.01 秒。没有全身实时布料求解或布料自碰撞。原有灯光、调色、抗锯齿、描边、原贴图多级纹理及反射逻辑不变。

## UI 制作记录

盘点了原 Texture2D、Sprite、预制体和已有 GearLab 画面。原面板为左侧 IMGUI，未找到可直接用的独立动作选择页。新增 uGUI 屏幕覆盖层，1440 × 810 参考画布采用 Expand。944 × 654 深蓝底板，青色日常和交流图标，浅杏色衣物图标。六个页签、十二张循环复用卡片、操作提示与底部交互提示独立。中文文本走 GearLab 原字体。检查室没有 EventSystem，输入按预制体 RectTransform 命中测试。可点区域为整张 198 × 152 卡片，图标区 60 × 60，RectMask2D 裁出两行，第三行随滚动进入视野。

| 类别 | 路径及复用 |
|---|---|
| 直接使用 | Assets/Sprite 中的 Close (Popup)、Z Sleeping、Clock Basic、Smile (Basic)、Chat (Points)、User - Chat、Heart、Light Bulb - On、Fire、Body、原上衣与靴子等白色精灵。按原透明区等比显示 |
| 尺寸及悬浮态 | Semi Rounded 原图 256 × 256，四边各 30，九宫格倍率 2.5，最小约 24 × 24。卡片文字左右各留 3 像素以上，独立修改前景和底板颜色 |
| 需新增 | 未找到能表现相应手势、家具和单件穿脱的匹配图标。[图标源文件](icons.cjs)使用 64 单位的独立矢量图形，在 Assets/ManakaRendering/ActionIcons 输出 28 个 192 × 192 透明精灵。预制体直接引用，均非占位图 |

[面板生成器](panel.py)写入层级、图标引用和中文动作表。每次调整图标或动作后重建预制体并核对 [文件清单](manifest.csv)。[静态校验](check.py)读取序列化矩形与实际图标，导出 SVG，用 sharp 渲染预览。衣料与家具生成入口沿用 [GearLab 导入说明](../gear-prefabs/README.md)。

[输入和 UI](../house-update/ui.txt) · [动作包与标记](../house-update/motion.txt) · [住宅及接近位置](../house-update/house.txt) · [衣柜及网格](fabric-mesh.txt) · [视觉](visual.txt) · [衣料受光](lighting.txt)。仅静态检查，未编译或运行 Unity。仍需实机确认楼梯连续通行、不同身高的坐卧接触、转身穿模、动作混合、物理幅度与帧耗。


### 女主普通行走

step-Walk 使用 Roxanne 的 WalkFwdSexy_KD_Fix（sharedassets1.assets:2827，roxanne_motion_0 中的 assets/roxanne/clip074.anim）。已静态回读资源包，循环 1.2 秒，130 条 Animator 绑定，前向平均速度约 1.287。普通走路按实际速度和人形缩放调节播放进度，仍由玩家控制器移动。自动步态沿用 step-Walk 的日常动作判定，手动播放条目独立。跑步、蹲行、蹲伏、丈夫和骨架不变。目录、预制体、生成脚本及 C# 语法已核对，未编译或运行 Unity，需实机复核脚步同步。
