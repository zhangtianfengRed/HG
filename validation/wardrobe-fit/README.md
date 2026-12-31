# 原配角色试穿和贴合核对

**后续更新** · 已增加本体适配入口和来源材质参数。原配与本体页现在共用 Appearance 数据，静止时使用各自来源待机片段。下文的兼容模式数值是首次适配时的基线。[当前结果和复核步骤](review/README.md)

主工程 Unity 2022.3.62f3，入口为 [GearLab](../../recreation/Recovered/Assets/GearLab.unity)。数据独立放在两个 StreamingAssets 来源目录各自的 Native 子目录中。角色切换只影响试穿页，离开本页会销毁生成的网格、材质和临时骨架。没有修改存档或原玩家。操作逻辑见 [角色构建与姿势映射](../../recreation/Recovered/Assets/Restored/SourceWardrobeActor.cs)、[衣柜](../../recreation/Recovered/Assets/Restored/SourceWardrobe.cs) 和 [GearLab](../../recreation/Recovered/Assets/Restored/GearLab.cs)。

## 使用

1. Roxanne 页默认显示 Roxi，催眠试穿页默认显示 Emma。分别配基础发型和一组上、下装。初始搭配是试穿页的选择。原商品、进度和动作条件仍可在详情及来源表查阅。
2. 选整套时先替换冲突部位，之后可以单独换件。点“隐藏外衣”可检查贴身层，并保留上衣、下装、连体衣、泳装、外套和它们的配色。点“显示外衣”恢复。鞋和袜各自保留。
3. 点“切回现有角色”可在原有 Manaka 试穿副本上对照同一套衣服。“使用原配角色”切回。切换时动作停止，保留已选装备和配色。离开页面会清理本次选择。WASD、Shift、C 的控制逻辑仍由现有角色提供。
4. 角色只在两个来源页使用。原角色兼容模式保留 78 个绑定槽，在原转换结果上加载 Appearance 中的几何和法线修正。不要把原配模式的测量结果套到兼容模式或其他来源上。

## 原件与实现

| 来源 | 身体与脸的原始渲染器 | 网格引用 | 骨架与装备 |
| --- | --- | --- | --- |
| [Roxanne](../../Roxanne接入说明.md) | level1 的 452046 和 451648 | sharedassets1.assets 的 2605 和 2677 | 68 个层级节点，61 个姿势映射，377 个穿戴及随身部件，另 136 个地面部件沿用原路径 |
| [HypnoWorker](../../HypnoWorker接入说明.md) | resources.assets 的 189607 和 192133 | resources.assets 的 12575 和 12165 | 297 个层级节点，63 个姿势映射，280 个穿戴及随身部件。护士装 16 件来自同配色的 Shinano 女主衣柜，需要适配 Emma |

- 来源身体和脸单独列入 [逐槽明细](../../服装资源明细.csv)。[Roxanne 原始网格清单](Roxanne-native.csv) 和 [HypnoWorker 原始网格清单](HypnoWorker-native.csv) 记录源引用、默认形变、初始顶点范围和拟合前哈希。最终文件用 [回读报告](live-check.json) 的哈希。
- 在来源目录的 Native/rig.json 按部件 ID 查原配骨骼表、网格偏移、每件骨骼下标表、形变和鞋跟。网格字节在 Native/meshes.rxb，附加形变在 Native/shapes.rxb。可穿戴部分的贴图、配色、道具动作仍查上层 catalog.json 和 textures.rxb。角色材质优先复用上层同 ID 资源，新增部分查 Native/look.json 和 Native/textures.rxb。
- 缺图先查 [Roxanne 材质](Roxanne-materials.csv)、[贴图与源偏移](Roxanne-textures.csv) 或 [HypnoWorker 材质](HypnoWorker-materials.csv)、[贴图与源偏移](HypnoWorker-textures.csv)。[原包一](../../../roxanne/input/source.txt) 与 [原包二](../../../hypnoworker/input/source.txt) 记录 F 盘原件目录。角色材质沿用兼容着色器。
- 身体、脸和衣服共用各自来源的骨架，按原绑定矩阵和权重还原到各自根空间。额外衣物关节归并到能映射的父级。身体和脸的最终网格与初始还原字节一致。原有角色动作由隐藏的试穿副本提供，只读取关节姿势差，整个人与装备一起按髋高等比缩放。未加载来源脚本或角色控制器。
- Roxanne 的 22 双鞋使用 [ShoesLogic.GetBlendShapeValue](../../../roxanne/analysis/refs/ShoesLogic.cs.txt) 的 Foot_heel_deep 数值。袜类联动参考 [OutfitLoader](../../../roxanne/analysis/refs/OutfitLoader.cs.txt)。Emma 的 17 双鞋以 Foot_heel 和 Foot_heel2 的 0、50、100 组合筛选，属于拟合结果。原袜子没有足跟形变时，取对应身体的足部位移场插值。鞋优先于袜子的默认足姿。只调整试穿演员离地高度。
- Emma 采用原模型记录的 (Wear bra)Breasts_Cow 身形。对不同胸型的衣物尝试原有形变，单穿时也尝试解除保存的局部收缩，按间距择优。局部修正沿体表法向外推，接缝合并平滑，随后复查三角形中心。源贴图、顶点数和三角拓扑保留。仅 9 个贴身部件在屈腿测量明显改善时重算了衣物权重。未重写身体权重。

## 静态核对和边界

[部件明细](fit-results.csv) 覆盖 657 个穿戴或随身网格，含同款的不同状态。共有 300 个服装部件，其中 275 个应用了局部间距或面内修正。头发、挂饰、道具、效果等其余 357 个部件保留源几何，不按紧身衣外推。地面放置或掉落部件通过各自来源验证器检查。目录选择项、部件和配色数量不可互换。

[采样汇总](fit-summary.json) 对比旧版 Manaka 试穿网格和新原配角色。按相同的顶点及三角形中心采样规则，以三轴投影选择候选体表，向内超过 1.5 毫米计入风险。表中数值为采样点比例。未命中的远处点也计入分母。孔洞、贴在衣内的装饰、刻意收起的几何、遮罩和封口面会影响估计。数字不能换算成画面中可见穿模面积或件数。

| 来源 | 部件 | 件数 | 旧版 | 原配加修正 |
| --- | --- | ---: | ---: | ---: |
| Roxanne | 胸衣 | 11 | 0.853% | 0.035% |
| Roxanne | 内裤 | 19 | 0.701% | 0.012% |
| Roxanne | 鞋靴 | 22 | 2.182% | 0.112% |
| Roxanne | 袜类 | 5 | 3.844% | 0.167% |
| HypnoWorker | 胸衣 | 4 | 4.940% | 3.401% |
| HypnoWorker | 内裤 | 10 | 0.560% | 0.000% |
| HypnoWorker | 鞋靴 | 17 | 3.239% | 0.390% |
| HypnoWorker | 袜类 | 16 | 2.362% | 0.212% |

- [几何复查](area-risk.csv) 用另一种指标，将中心点可能深入身体的面按面积加权。列出静止和合成屈腿两种姿势，后者用于发现权重问题，不包含 Unity 动画播放。[鞋袜组合复查](shoe-sock.csv) 对每个来源做笛卡尔积，110 加 272 组，每组两种姿势。检查同一足姿下鞋、袜各自和身体的关系，没有判定鞋袜彼此遮挡和其他多层衣物的相交。
- 仍需优先观察 Emma 的基础 bra、shoes、cuthott_sandals、sokubaku_socks、psu_blouse_rollup、openblazer_skirt、MeroNurse_bodice，以及 Roxi 的 ThighHighs 和部分拉下状态。基础 bra 有 629 个顶点估计深入超过 30 毫米，部分集中在网格内部，避免将这些部分强拉到外面。真实可见程度未知。
- 未编译、未启动 Unity、未启动来源游戏。动作重定向、表情、头发和裙摆物理、材质透明度、脚底触地、叠穿和实际画面均未实测。Player.prefab、Selestia_body.asset、ManustiaAvatar.asset 和 GearLab.unity 已对照既有 SHA-256 基线。

## 复查顺序

在本目录使用带 numpy、tree_sitter、tree_sitter_c_sharp 的 Python。设置 PYTHONDONTWRITEBYTECODE=1，TEMP 和 TMP 指向本目录的 temp，PYTHONPATH 指向 D:/rev/tools/python-unity。只需复核时执行下面两行。

```powershell
python -X utf8 check.py --live
python -X utf8 area.py --live
```

来源基础包另在各自项目执行 `python -X utf8 analysis/validate.py`。在 hypnoworker 另执行 `python -X utf8 analysis/syntax.py`。清单更新会读取对应的 -base-rows.csv。只复核不加 --index。

重新拟合使用 data-only 输入。先逐个来源执行 extract.py 和 materials.py，参数为 Roxanne 或 HypnoWorker，再执行 variants.py HypnoWorker 和 choose.py。之后运行 fit.py、check.py、area.py 检查 final 目录。脚本依赖来源项目已解析的证据、UnityPy 和 F 盘原始数据。首次接入用的 install.py、inventory.py 留作变更记录，带旧版本检查，不能用于重复覆盖工程。新结果发布前先比较当前文件和清单。原文件备份位于 before。

