# LoveRoom 本体适配与来源记录

在主工程的 [GearLab](recreation/Recovered/Assets/GearLab.unity) 中进入「本体适配 → LoveRoom」。衣柜顶部可选 Maya、猫又、白龙，默认试穿白龙白色毛衣、泡泡袜和丝带长发。选择来源只更换试穿资源，仍用 Manaka 的预览副本。换发型暂时隐藏副本原发，卸下恢复。角色选择仅筛衣柜，动作按共用动作库列出。

## 入口与范围

| 页面 | 内容 | 原始依据 |
|---|---|---|
| 衣柜 | 16 套原款、18 种发型、17 项配饰、11 个袜类选项。Maya 同一款连体袜有 3 种版型。另列 158 项单件及 16 项非默认部件 | [三套衣柜](../love-room/evidence/OutfitCatalog.json)和[场景节点](../love-room/evidence/parts.csv) |
| 详情及状态 | 24 组源配色或样式。16 个变化套装和 37 个变化单件可与原款切换。34 处替换网格、3 处原形变、14 处按配置隐藏 | [状态表](../love-room/evidence/states.csv)。隐藏只对原本穿上的部件生效，未复刻逐步拖动交互 |
| 动作 | 常规库 191 条，另列 209 条补充定义。原始同名片段按资源 ID 区分 | [原动作表](../love-room/evidence/animations.csv) |
| 体位、体位·慢、体位·快 | 164 条主配置，104 条同时有慢和快的独立片段。60 条采用原循环时段，其余播放对应全片段。复用动作库 | [时段对照](../love-room/evidence/poses.csv) |
| 表情、动态表情 | 43 个预设含普通复位，69 条动态轨道也会跟随相应动作。30 Hz 采样非加权 Hermite 曲线 | [通道对照](../love-room/evidence/shape-map.csv)。112 个源名称中 80 个可直接或近似对应，32 个空白含标记、眼泪、局部睫毛与高光等 |

只播放 femaleClip。title-idle 两侧原本共用 TitleIdle_Maya，未引入其他男方片段、原游戏脚本、音频或事件。没有搭档、床位锚点、双人 IK、原场景和剧情交互。未替换身体、骨架、Avatar 或玩家存档。WASD 沿用试穿室移动逻辑，移动会退出动作预览。

## 证据与开放条件

原目录 D:/BaiduNetdiskDownload/B1995/B1995.DN/B1995/PC/LoveRoom，Unity 6000.4.8f1 Mono。目标 Unity 2022.3.62f3。读取 LoveRoomPlayer_Data 内的 Managed/Assembly-CSharp.dll 字段、level1 场景、sharedassets1.assets 与外部纹理数据。见[输入哈希](../love-room/evidence/inputs.csv)、[脚本组件](../love-room/evidence/components.json)、[字段](../love-room/evidence/fields.json)。

OutfitController 的场景组件 13501、13596、13597 对应衣柜 3660、3662、3663，三者合计 60 条主配置。节点名错位处按网格、父层和材质槽核对。猫又组合发型中 6 个空网格为零顶点、零索引，使用原合并网格。白龙发型目录中默认关闭的耳朵和角没有作为独立发型计入。removedObjects 不计入在售清单。衣物变化和配色不增加原款数。

PlayerSaveData 有 unlockedActionIds，RomanceSaveData 有 unlockedEvents。400 个定义的 unlockCondition、requiredOutfitIds 和 requiredPropIds 均为空。源衣柜有持久化换装状态。未确认逐项购买、好感或剧情条件，不推定全量初始开放。只在本地试穿中列出，[条件对照](../love-room/evidence/access.csv)保留数据库和体位引用。源定义的 includeInReleaseBuild 均为 false，licenseStatus 为 Unknown。当前数据在 StreamingAssets 内，打包前需排除未获发布授权的内容。

## 贴合、材质与检查

三套原骨架的绑定矩阵和四肢锚点映射到 Manaka。Maya 的 Hips约束节点 8211 按原 Hips 9304 处理，避免带入场景坐标。322 份网格共 2,031,878 个顶点，105 份含局部跟随通道。只改衣物网格、权重与形变。长发、裙摆和挂件跟随对应骨骼，未移植原物理组件。

材质使用主项目 URP、lilToon 和自定义特性。239 个材质，1,498 个映射槽，431 个纹理资源含 7 个立方图，411 个含多级纹理。53 份网格保留额外 UV。183 个材质沿用同名 Shader，49 个 Poiyomi、3 个优化版 lilToon、3 个 Fresnel 和 1 个宝石材质通过兼容 Shader 近似。缺图先按[总表](服装资源明细.csv)查部件和原始材质 ID，再看[源参数](../love-room/evidence/original.json)、[着色器对照](../love-room/evidence/shader-map.csv)及[纹理路径和偏移](../love-room/evidence/textures.csv)。原来没有主贴图的材质需核对常量色、第二层和遮罩。

[顶点筛查](../love-room/evidence/fit-risk.csv)按已引用且非退化的三角面取样，不含头发。猫又短裤 13293 的 1,064 个点均属 FurOFF 权重 100 的收起毛边，其余 37 点在猫尾和美甲，保留连接位置。[局部修正](../love-room/evidence/local-fit.csv)和[内部校正](../love-room/evidence/interior.csv)记录了袜子、泳装、手套和鞋子调整。没有补洞或更改透明度来遮挡皮肤。

[面级抽样](../love-room/evidence/pose-check.csv)覆盖 16 个代表网格的三角形重心及边中点，抽样姿势为静止、左右摆动和两种迈步。389,580 次采样中 333 次疑似深入超过 1 毫米，静止 84 次，摆动 112 次，迈步 137 次。优先检查白龙婚纱胸衣及变化款、Maya 连体与连裤袜、白龙白色毛衣配鞋、猫又针织短裤和泳装。透明裁剪、设计开口和重复姿势会影响可见性，不能按命中数推断实际破洞。统一视觉脚本中零穿模提示仅针对 NTR Master 的旧表。

[结构验证](../love-room/validation/static.txt)、[资源链接](../love-room/validation/links.txt)、[统一渲染](../love-room/validation/visual.txt)及 [NTR Master 回归](../love-room/validation/ntr.txt)均为静态结果。未运行或编译 Unity。后续实机检查同机位的原款与变化款、透明边缘、动作循环时段、表情复位、步态和换发后恢复。源资源、脚本及复查命令见 [LoveRoom 状态](../love-room/STATUS.md)。
