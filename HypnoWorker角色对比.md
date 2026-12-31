# HypnoWorker 角色对比

打开 [GearLab 场景](recreation/Recovered/Assets/GearLab.unity)，选第三排最右侧的「催眠角色」。可按名单直接点选，或用「上一位」「下一位」循环浏览。点「看近景」跟随脸部，再点「看全身」恢复原镜头。标记当前角色，选择另一位，点击「对比」可在两人间来回切换。标记保存在当前检查室的内存里。沿用右键旋转、滚轮缩放、WASD 移动和 Tab 收起面板。

这里比较每个预制体的默认穿搭。原「催眠试穿」保留 Emma 装备预览，「本体适配 → 催眠试穿」依旧给 Manaka 试衣。新页单次只加载一个独立模型，不改变原玩家的身体或骨骼。按髋部高度适配预览比例，不能据此判断原游戏的绝对身高。

## 名单

| 顺序 | 角色 | ID | 模型系列 | 脸部网格 ID | 默认可见部件数 |
|---:|---|---|---|---:|---:|
| 01 | まゆ | emma | Milltina | 12165 | 12 |
| 02 | ここあ | ichigo | Ichigo | 10644 | 28 |
| 03 | 千紘 | moe | Moe | 10651 | 8 |
| 04 | ねむ | yumeka | Yumeka | 10654 | 17 |
| 05 | みこと | rindo | Rindo | 10653 | 12 |
| 06 | みつ | manuka | Manuka | 10648 | 21 |
| 07 | りお | kikyo | Kikyo | 10645 | 12 |
| 08 | しの | maya | Maya | 10649 | 14 |
| 09 | ひなた | galge | Milltina | 12165 | 19 |
| 10 | さき | berry | Ichigo | 10644 | 22 |
| 11 | なぎさ | shinano | Shinano | 10652 | 17 |
| 12 | めろ | mero | Milltina | 12165 | 13 |
| 13 | ゆあ | milfy | Milfy | 10650 | 19 |
| 14 | いろは | mafuyu | Mafuyu | 10647 | 9 |
| 15 | さよ | mayonaka | Manuka | 10648 | 15 |
| 16 | こがね | kogane | Milltina | 12165 | 11 |
| 17 | るい | rui | Kikyo | 10645 | 9 |
| 18 | みお | mio | Manuka | 10648 | 15 |
| 19 | すみれ | kumaly | Kumaly | 10646 | 16 |
| 20 | のあ | noa | Kumaly | 10646 | 18 |
| 21 | りん | rin | Kumaly | 10646 | 23 |

## 数据和验证

源为 [HypnoWorker V1.4 本地包](../hypnoworker/input/source.txt)，Unity 6000.3.11f1 IL2CPP。目标为 Unity 2022.3.62f3。以 resources.assets 的 text/heroines 13430 顺序与 [HeroineModels 引用](../hypnoworker/evidence/hmodels.json)、[预制体层级](../hypnoworker/evidence/roster.json) 交叉核对。npc1、officer、officer2 未列入。原商店解锁和玩家存档不参与预览。

21 位角色有 12 个基础脸部网格、21 组脸部材质、19 个身体网格。按预制体的启用状态选择 330 个渲染部件，保留默认形变、原发型、衣物、配饰、法线及材质叠加层。共 1,742,137 个顶点。每个角色用自身关节层级和绑定矩阵读取试穿副本的姿势。未还原头发与裙摆动态物理、游戏内表情驱动、剧情换装或用户存档。源配置可能在运行时覆盖默认装扮。

运行文件位于 Assets/StreamingAssets/HypnoCast。沿用 GearLab 的 URP、lilToon 和统一灯光、抗锯齿、描边规则。218 个材质均有同名 Shader 模板。440 个纹理资源含 425 份多级纹理、5 个立方图。260 份数据按解压后字节核对，直接引用原 HypnoWorker 数据流，其余 180 份放在新目录。不能单独移动该目录，重打包 HypnoWorker 后应重建共享偏移。缺图时按 [433 行槽位明细](../hypnoworker/evidence/cast-inventory.csv) 查角色和部件，在 [原始材质](../hypnoworker/evidence/cast-original.json) 找纹理 ID，再查 [文件与偏移](../hypnoworker/evidence/cast-textures.csv)。

[逐角色检查](../hypnoworker/evidence/cast-check.csv) · [模型清单](../hypnoworker/evidence/cast-models.csv) · [默认形变与网格指纹](../hypnoworker/evidence/cast-parts.csv) · [静态结果](../hypnoworker/evidence/cast-verified.json) · [统一视觉检查](../hypnoworker/validation/cast-visual.txt) · [跨来源引用检查](../hypnoworker/validation/cast-links.txt)。

静态回读通过。Player.prefab、Selestia_body.asset、ManustiaAvatar.asset 及 GearLab.unity 和旧哈希一致。没有启动 Unity 或游戏，未验证实机外观、近景裁切、走动穿模和连续切换性能。后续可对比 01 和 09 的同脸模不同材质，以及 19 至 21 的同系列造型。切换至旧页后检查镜头和角色恢复。
