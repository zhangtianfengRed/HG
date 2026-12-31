# GearLab 预制体与迁移衣柜

角色预览、原配骨架、外形与发型动态见[当前制作记录](../hair-switch/README.md)。与下文四类服装输入一起维护 [GearActors 输入](actors.py)。体型与浓淡改为导入时准备通道。

当前的移动、家具挂点、动作面板、动态衣摆及[后续核对](../house-actions/README.md)沿用下列导入管线。

## 试穿路径

[服装入口](../../recreation/Recovered/Assets/Restored/SourceWardrobe.cs)以前按目录中的偏移量逐件读取网格，脱下即销毁。现在按来源、模式和物品键加载 Resources/GearWear 下的一件预制体，挂到对应的预览身体或原配角色上，绑定已有骨骼和控制通道。实例保留换色、显隐、穿脱、换装冲突、衣料受光及动作逻辑。退出只释放穿戴实例和预览材质副本。预制体缺失或子件不符时中止此次穿戴，保留之前的衣物。没有运行时拼装后备路径。

来源包括 HypnoWorker 与 Shop、Roxanne、LoveHotel、NTRMaster、LoveRoom、Atelier，HypnoCast 的人物预制体独立。Local 是本体适配，Preview 为两种原配试穿页切回现有角色后的预览，Native 是原配角色和独立人物。来源、模式、款式和穿脱状态分别计数。统计数不能直接当成独立衣服数量。原生衣柜沿用既有预制体。原装备、解锁条件、角色骨架、原版开口、透明遮罩与染色表不变。

## 制作与导入

[wardrobe.py](wardrobe.py) 从现有来源目录生成可重复的索引，保留未穿戴状态、套装和单件、商店扩展、变体材质和原配骨架的绑定顺序。原始数据变更后在项目根目录执行 `python -B -X utf8 validation/gear-prefabs/wardrobe.py --write`，再执行静态检查。已有文件内容不变时不会重写。删除或重命名目录条目时需核对过期文件，生成器不会自动删除资产。

| 文件 | 编辑器导入结果 | 用途 |
|---|---|---|
| GearBake/Images 下的 .geartex | Texture2D 或 Cubemap | 解压原有贴图、合入多级纹理，沿用色彩空间、原格式和采样设置 |
| GearBake/Meshes 下的 .gearpart | Mesh | 读取顶点、权重、索引和 UV，应用原法线或重算，生成切线，依次写入动作、原配变形、跟随、开合、体型通道 |
| Resources/GearLooks 下的 .gearlook | Material | 绑定原贴图与着色器，保留参数、关键词、渲染队列及禁用的通道，按 GearLab 规则处理一次描边 |
| Resources/GearWear 下的 .gearwear | GameObject 预制体 | 按原顺序建立子件及渲染器，引用共享网格和默认材质，额外配色按需加载 |

[导入代码](../../recreation/Recovered/Assets/Restored/SourceWardrobeBake.cs)仅参与编辑器构建。[预制体导入器](../../recreation/Recovered/Assets/Editor/GearOutfitImporter.cs)把 GameObject 设为主资产。衣物源文件扩展名为 .gearwear，Unity 在导入时生成预制体，项目中无需第二份 .prefab 文件。四类文件都保留稳定的 .meta。原始流和导入结果的依赖分别登记。首次导入需要时间及 Library 空间。3,360 条纹理记录含多级纹理的原格式数据共约 12.85 GB，按引用记录累加，非运行时常驻量。保留原 StreamingAssets 便于复核及重导，出包时需注意与导入资产同时收录的体积。

体型公式对七个局部滑杆为线性组合，按轴保存正负两帧，跳过全部为零的轴。调节时服装只更新实例权重，身高仍使用预览根节点缩放。预览身体和独立外形选项沿用用户主动调整时的处理。切换原配角色仍会建立其独立的预览骨架。首次穿戴和首次换色仍有按需资源加载，动作包按需播放。

## 场景

[assets.py](assets.py) 从原屋和检查室规格生成 [GearLabHouse.prefab](../../recreation/Recovered/Assets/ManakaRendering/GearLabHouse.prefab) 和 [GearLabCinema.prefab](../../recreation/Recovered/Assets/Resources/GearLabCinema.prefab)。住宅两层都保留，44 组网格各带一份供相机检测与玩家行走的碰撞面。室内镜头从观察点朝期望机位做球形扫掠，按近裁面留出空间，遇障碍立即拉近并扩大视场，解除遮挡后平滑退回，退出住宅恢复原视场。颜色和深度通道均已移除裁切。检查室布光、调色、抗锯齿和衣料反射规则保持原方案。

## 静态核对

- [衣柜](wardrobe.txt) 覆盖 3,127 个预制体输入，含本体适配 1,770、切回本体预览 667、原配及独立人物 690。核对 5,589 个子件引用、3,871 份网格记录、2,935 份材质和 3,360 份纹理的路径与偏移。执行 `python -B -X utf8 validation/gear-prefabs/check.py --inflate` 可复核全部压缩贴图块。
- [住宅](house.txt) 核对两层几何、默认视角、场景引用与六份现行来源清单。离线射线近似不能替代 Unity 物理扫掠。
- [视觉基准](visual.txt) 与 [衣料](fabric.txt) 沿用现有静态检查。没有编译或启动 Unity，未验证编辑器实际导入、运行帧耗、内存峰值与最终画面。
