# GearLab 住宅 · 日式推拉门

[住宅预制体](../../recreation/Recovered/Assets/ManakaRendering/GearLabHouse.prefab) · [门扇行为](../../recreation/Recovered/Assets/ManakaRendering/GearSlidingDoor.cs) · [离线建模](../house/doors.py) · [通行检查](check.txt) · [交互检查](interaction.txt)

| 区域 | 门型 | 预览 |
|---|---|---|
| 客厅通玄关、餐厨通走廊、二楼书房 | 竖向木格，腰部木板 | [客厅](koshi.png) |
| 一楼和室 | 细格障子 | [关闭](shoji.png) · [滑开](shoji-open.png) |
| 二楼主卧、次卧 | 日出山景襖门，双面可见 | [关闭](fusuma.png) · [滑开](fusuma-open.png) |
| 洗衣间、一楼浴室、二楼浴室 | 雾蓝密格门 | [浴室](bath.png) |

## 操作

走到门任一侧约 1 米内，看到提示后按 F。两扇沿不同深度的轨道收入同侧墙内，全行程约 0.56 秒。再次按 F 关门。站在门槛上时先退开，关门中走进门口会自动重新打开。门扇有独立的箱形碰撞体，随轨道移动。[镜头](../house/README.md#镜头验收)默认局部淡出，原版避障使用门扇碰撞面。家具使用中仍优先起身。门的开关状态随当次住宅实例保留，不写存档。

## 制作与验证

复查主工程的 door01、door02、door03 与迁移网格清单，未找到适配现有洞口和轨道的日式成套门。沿用原有 8 处门框、GearLabWalls 材质、室内图集色板和相机避障。新增餐厨走廊短隔墙与第 9 个入口，客厅与餐厨保持开放，保留原外门和阳台。移动玄关门洞中原有的灯开关。调整餐厨和书房默认镜头方向。独立展示的 KaedeHouse 和 GLB 不变。

由 gear-prefabs/assets.py 的 residence() 在制作阶段写入 9 组门框轨道和 18 片门扇，27 个网格在 ManakaRendering/DoorMeshes。住宅实例化后只改变门扇局部位置。固定轨道和隔墙参与光照烘焙，移动门扇不烘入静态阴影。原角色、灯光、调色、抗锯齿、描边、贴图多级纹理和反射配置均保留。

[静态检测](../house/gearlab/sliders.py)从实际预制体回读门、网格和碰撞引用，检查 24、30、60、120 Hz 平滑行程、闭合搭接、侧向收纳、双侧接近与打开后的 42 厘米宽通行采样。[住宅检查](../house/gearlab/check.py)还包含 7 个默认站位和 11 个家具挂点。预览按真实网格离线投射，滑开图展示 68% 行程。没有编译或运行 Unity，实机仍需确认按键、镜头跟随和不同速度下的碰撞。
