# LoveHotel 接入说明

渲染更新见 [统一渲染与自动材质适配](渲染/统一渲染与自动材质适配.md)。76 份材质、433 条贴图关联，补齐 cubemap_selecor 六个面。以下旧版材质描述仅作历史对照，未做 Unity 实机验收。

GearLab → 本体适配 → LoveHotel 使用 Manaka 预览副本，默认日常装。12 套衣物、16 个隐藏或替换状态、13 个发型条目、9 副眼镜和 9 个装备道具。计入商店 0–19，试穿不检查购买状态，不写原存档。动作区有 125 个人形片段和 15 个单独表情，其中 15 个人形片段和 8 个表情为零时长静态姿势。

## 来源与入口

原包位于 `D:\BaiduNetdiskDownload\B1632\B1632.DN\B1632\PC\lovehotel`，Unity 6000.1.2f1。目标为 recreation/Recovered，Unity 2022.3.62f3。沿用 Unity 以保留原始网格、骨骼、贴图和人形动画。未运行 EXE。输入见 [文件哈希](../lovehotel/evidence/sources.csv) 与 [原路径](../lovehotel/input/source.txt)。主工程资源位于 [StreamingAssets/LoveHotel](recreation/Recovered/Assets/StreamingAssets/LoveHotel)，脚本为 [GearLab.cs](recreation/Recovered/Assets/Restored/GearLab.cs) 与 [SourceWardrobe.cs](recreation/Recovered/Assets/Restored/SourceWardrobe.cs)。Native/rig.json 仅记录初始服装。没有修改 Player、Avatar、Manaka 身体或骨架。

## 角色、装备与条件

level2 的 Tina 使用 MilltinaAvatar（sharedassets2.assets 第 496 号对象），GirlController 为 10431。核对 level2、3、4、6、7 的同一角色及 Girl_Menu、Girl_ADV、Girl_Sex、Girl_Training 四个控制器，排除男性角色、对手模型、场景家具、液体特效、碰撞壳和辅助用手。单品来自 [渲染器表](../lovehotel/evidence/parts.csv)。lh 后为 level2 的渲染器编号，lh410651 例外，指向 level4 的 10651，使用原发带的骨骼名字哈希重排 142 个绑定。发型条目包含同款不同配置。

[商店原始记录](../lovehotel/evidence/shop.csv) 取自 ShopItem 序列化偏移 32、48 和子节点日文文本。价格按数值字段推定，界面 88888 P 为占位文本。具体购买回调、前置剧情和存档字段未确认。下表按文字、模型层级及服装控制器引用配对，未将隐藏网格等同于额外商品。

| 商店编号 | 原数值 | 按编号顺序对应的模型 |
|---|---:|---|
| 0–4 | 1000 | 猫耳 1、猫耳 2、牛耳、牛角、遮眼罩 |
| 5–9 | 1000 | 纹饰、左右单眼罩、颈链、双手束具、双脚束具 |
| 10–14 | 3000 | 运动内衣、束带比基尼、衬衫、女仆比基尼、海蓝比基尼 |
| 15–19 | 3000 | 浴巾、针织内衣、宽松衬衫、胶衣、猫耳女仆 |

另有 Private 和 UnderWear。按默认子节点组合整套，保留隐藏部件单独试穿，包括松开浴巾、破损袜、替换内衣和 Del 子树的旧部件。场景款保留 level4 的发带网格和三组鞋袜材质变化。未确认所有隐藏状态能在原版正常触发。

## 贴图与适配

[逐槽明细](../lovehotel/evidence/inventory.csv) 先查渲染器、材质 ID，再按 [原材质参数](../lovehotel/evidence/original.json) 和 [贴图偏移及哈希](../lovehotel/evidence/textures.csv) 查 sharedassets2.assets、sharedassets4.assets 与对应 resS。输出为 textures.rxb、Appearance/profiles.json。10 个材质原本未指定主图，保留纯色或 MatCap。75 份 lilToon 材质使用现有 WardrobeToon 近似，其余使用兼容材质。无依据时不要替换纯色材质的贴图。

[网格记录](../lovehotel/evidence/geometry.csv) 与 [贴合方法](../lovehotel/evidence/fit.csv) 记录 78 项目标骨骼表映射、原始绑定空间转换、表面修正和脚趾姿势。35 个部件有额外跟随通道。[叠穿检查](../lovehotel/evidence/layers.csv) 记录束带比基尼上衣与内层两组重叠区域，正面和正负摆动模拟中近重合计数降至 0。不能据此推断所有动作无穿模。

## 动作与核对

[动作来源](../lovehotel/evidence/animations.csv) 记录 142 个不同控制器引用。125 个人形片段移至目标版本资源包，去掉事件，逐段比对流式、密集及常量曲线。15 个单独表情按 [同名通道](../lovehotel/evidence/face.csv) 恢复，另有 97 个人形片段附带同名表情。Init 和 Normal 没有可用的非零同名表情，未做独立播放项。预览场景未生成搭档，道具交互与站位没有自动配对。

静态检查通过。171 个网格部件共 990,029 顶点，76 个材质、169 张贴图，运动曲线、骨骼索引、文件摘要及 C# 语法均已核对。未运行游戏或编译 Unity。未复原原版物理、双方互动定位、购买流程和剧情条件。动态穿插、链条朝向、发型与脸部贴合和透明材质仍待实机确认。 在 D 盘工作区用已配置 UnityPy 的 Python 从 projects/lovehotel 运行 `python -B -X utf8 analysis/verify.py --live`。

[校验清单](../lovehotel/evidence/manifest.csv) 包含已安装数据和两个主脚本。提取脚本见 [analysis](../lovehotel/analysis)，顺序为 inventory、shop、catalog、motion、face、material、geometry、fit_player、layers、normals、scripts、verify。publish 只用于首次发布，避免覆盖后续编辑。若文件变化，先比对旧清单。


## LoveHotel 纹饰与动作复核

GearLab → 本体适配 → LoveHotel。Inmon 使用腹部前表面投影和插值蒙皮，未修改身体或骨骼。静态 12,800 个三角形中心最小间距 0.83 mm。移动、其他配件及双人互动定位尚未验证。
原包 237 条动画见 D:/rev/projects/lovehotel/evidence/clip-audit.csv。玩家控制器引用 142 条，125 条人形、15 条独立表情、2 条复位。修正混合绑定宽度后新增 18 条随动作播放的表情，未新增全身动作。原场景分组拆出抬臀、侧卧、桌边、床上、沙发、亲密互动、背向、墙边，保留原名检索。
本次只做静态验证。原始网格快照见 evidence/pre_decal，仅适用于本批次。重建顺序为 face.py、decal.py、audit_actions.py。部署后在 D:/rev/projects/lovehotel 用配置了 UnityPy 的 Python 执行 python -B analysis/verify.py --live。下一步在编辑器检查移动和动作切换。

## LoveHotel 女性角色与套装复查

静态扫描 level0–7 与 10 个 .assets 文件，含未激活节点。level2、3、4、6、7 各有一个 Tina 使用 MilltinaAvatar。ShinanoHair 位于 Tina 的 HairType 下，Noir_Lair 属于 MaidBikini。level4 额外的 Face_Half、Hair_Half 属 Man。当前包未见第二套独立女性衣柜。线上工程目录的 171 个网格均有试穿条目引用，含 12 套套装和 3 套的场景材质选项。未修改运行资源或编译。
在 D:/rev/projects/lovehotel 执行 python -B analysis/roster.py 可复核，见 evidence/roster.csv 与 evidence/wardrobe-sets.csv。仍需实机检查动态贴合。
