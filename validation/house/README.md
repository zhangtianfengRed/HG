# 枫之家 · 日式两层独栋

[Unity 预制体](../../recreation/Recovered/Assets/KaedeHouse/KaedeHouse.prefab) · [通用 GLB](KaedeHouse.glb) · [物件清单](manifest.json) · [复用明细](reuse.csv) · [静态记录](static.txt)

## GearLabLook 试衣布景

### 墙面装饰与摆件

[静态检查和前后对比](../house-decor/README.md) · [次卧门口](../house-decor/doorway.png) · [滑开后](../house-decor/doorway-open.png)

室内装饰在生成 GearLab 网格时整体贴合支撑面。改动门洞、墙面、窗帘或桌柜后，重烘焙并运行 ../house-decor/check.py 复查。传入 --preview 可同时生成门口和楼梯的离线预览。

### 日式推拉门

[门型、操作和静态验证](../house-doors/README.md) · [和室障子](../house-doors/shoji.png) · [山景襖门](../house-doors/fusuma.png) · [滑开](../house-doors/fusuma-open.png)

住宅内 9 处入口共 18 扇门，靠近两侧按 F 开关。客厅和餐厨各有面向走廊的门，保留开放式起居布局。

### 动画风格室内

[客厅朝餐厨](gearlab/paint/kitchen.png) · [客厅](gearlab/paint/living.png) · [餐厨](gearlab/paint/dining.png) · [和室](gearlab/paint/washitsu.png) · [玄关](gearlab/paint/hall.png) · [主卧](gearlab/paint/bedroom.png) · [书房](gearlab/paint/study.png) · [次卧](gearlab/paint/kids.png)

GearLab 两层住宅平面长宽各为原来的 1.4 倍，面积约为 1.96 倍。层高和每级踏步高度保持原值。[离线布局](space.py)使用原模型的面分组移动餐椅、沙发、床组及桌面小件。44 个室内网格独立写入 ManakaRendering/InteriorMeshes，渲染及碰撞共用。同步调整 7 个站位、侧窗及 11 个交互点，重烘焙窗光、灯光及环境遮蔽。[扩建检查](../house-update/house.txt)。

以上为扩建后的[离线预览](gearlab/paint/preview.py)，按 Unity 网格、房间站位和材质公式计算，不含角色、实时投影、Unity 纹理压缩和镜头后处理。下方的独立预制体和 GLB 保留原材质。

[生成器](gearlab/paint/bake.py)按原 UV 岛重建 4096² 图集，四组入射方向只在射线首先遇到窗面或纸窗时受光。灯下遮挡和近处环境遮蔽包含复用家具。Alpha 0 表示带烘焙明暗的表面，126 表示共享色块，255 表示发光。室内预制体直接引用 GearLabWalls 和 GearLabFurniture 两份材质。家具仍读原 2048² 图集，着色器按从左上角起每格 408 像素、每行五格识别来源。重新打包时同步核对 [FurnitureColor](../../recreation/Recovered/Assets/Resources/shaders/GearLabInterior.shader) 与预览脚本。

沿用下方制作环境，模型变更后依次运行 ../gear-prefabs/assets.py、gearlab/paint/bake.py、gearlab/check.py、gearlab/paint/preview.py 760。窗景为静态绘制，改家具位置需要重烘焙。上方离线房间图沿用原版避障构图。[本次视觉静态检查](gearlab/paint/visual.txt)。

### 切换与站位

打开 GearLab，在检查室面板点「进入住宅」或按 **F7**，首次进入从一楼客厅开始。**F6** 切换到下一间，面板也可前后切换。依次为一楼客厅、餐厨、和室、玄关，二楼主卧、书房、次卧。右键环绕、滚轮缩放、全身和特写沿用检查室操作。

住宅使用电影模式。**F9** 和滑块调节角色阴影。**F7** 退出并恢复进入前的日间或电影模式。**F8** 直接退出到日间。住宅固定，原检查室地面碰撞暂停。WASD 按镜头方向移动，靠近座椅、沙发与床按 F，再按一次或移动离开。E 打开动作选择。[当前接近位置和验证记录](../house-actions/README.md)。

[配置](../../recreation/Recovered/Assets/Resources/GearLabHouse.asset)直接引用[室内预制体](../../recreation/Recovered/Assets/ManakaRendering/GearLabHouse.prefab)，两层的建筑和家具在制作阶段按原变换放好。墙面和家具材质引用[室内着色器](../../recreation/Recovered/Assets/Resources/shaders/GearLabInterior.shader)。[站位代码](../../recreation/Recovered/Assets/ManakaRendering/GearLabHouse.cs)中每项为房间名、预制体局部 X、脚下高度 Y、Z 和相对镜头的水平角。进入和换房时对齐一次，再转镜头时房间方向保持固定。住宅层级或尺寸调整后应重新核对站位。

[专项检查](gearlab/check.py) · [静态结果](../house-actions/house.txt) · [现行视觉检查](gearlab/verify.txt) · [布料检查](gearlab/cinema-fabric-check.txt)。七处按半径 0.34 米检查 7,623 对上下射线，最小净空约 2.27 米。和室榻榻米缝处最大落差 12 毫米。未编译或运行 Unity，以下离线房间图用于查看模型，不能代表实际试衣画面。

### 镜头验收

进入住宅，在房间选择下方的「镜头」栏切换。当前住宅实例会记住选择，重新启动默认使用「局部淡出」。切换不重置房间、角色、搭配或手动缩放。

**局部淡出** 保持玩家设定的距离与视场。贴近镜头的表面在视野边缘也会淡出，常规距离下到 0.56 米恢复。特写时范围收窄。更远的部分按 11 个角色关节点的投影和深度计算。[ManakaLookFeature](../../recreation/Recovered/Assets/ManakaRendering/ManakaLookFeature.cs) 先单独记录未裁切的住宅深度，再在透明物之后叠加最近的遮挡面，不写相机深度。最强淡出时保留 18% 不透明度，沿物件的深度突变绘制深紫细线和浅色内沿，分别为 78% 和 40% 不透明度。平整墙面只留原色和纹理，淡出区域本身不描边。仅影响住宅着色器的墙、门、楼板、装饰与家具。角色、NPC 和物理碰撞保留。

**原版避障** 保留原球形扫掠逻辑。44 组基础网格、9 组固定门框与 18 个移动门扇的相机碰撞面都在预制体内，使用第 2 层，只与第 6 层玩家发生物理接触。镜头从观察点向目标机位扫掠，遇阻时收近并将视场扩大至最多 68°，离开障碍后平滑回退。退出恢复进入住宅时的视场。检查室原有布景和补光由 [GearLabCinema.prefab](../../recreation/Recovered/Assets/Resources/GearLabCinema.prefab) 提供。

建议在次卧关门后沿墙环绕，再拉近至特写、移到椅背后，原地切换两种模式对比。[住宅静态检查](gearlab/camera-house.txt)核对原版函数与存档一致、相机设置和 7 个站位。3 份已更新的共享脚本采用 motion-manager/manifest.csv 核对，较早的来源清单保留原值。[遮挡检查](gearlab/sight.py)在住宅网格上用简化姿态和射线检查 2,016 种机位，并检查斜平面以及 9 组推拉门关闭、半开、全开时的前景边缘，见[结果](gearlab/sight.txt)。没有运行 Unity，实际透明叠加、景深与性能待实机验收。

## 房间与预览

| 区域 | 用途与视角 |
|---|---|
| [一层](ground.png) | [下沉玄关与楼梯](hall.png)、[客厅](living.png)、[餐厨](dining.png)、[榻榻米和室](washitsu.png)、[洗衣区](wash.png)、浴室 |
| [二层](upper.png) | [主卧](bedroom.png)、[带书桌的卧室](study.png)、[带笔记本电脑的卧室](kids.png)、卫浴和阳台 |
| [建筑外观](front.png) | 交叉坡屋顶、木饰面、平台、门柱和庭院 |

沿用项目的冷暖对比，以浅墙和木饰面衬托角色。窗边偏冷，床头灯和纸灯偏暖。室内优先，窗内远景、窗面反射、局部亮度与接触暗部为静态贴图。灯罩采用发光材质，没有实时局部灯光。预览由同一批几何、UV 和图集离线投光生成，未加入项目角色或运行 Unity。

## 放置与编辑

- 工程内资源目录为 `Assets/KaedeHouse`，预制体根节点按米建模，Unity 的 Y 轴向上，房门朝 −Z。用根节点整体移动，比例保持 1。保留 GearLab 原场景和原角色骨骼。
- 一层地板高 0.45 米，二层 3.35 米。隐藏 Roof 可看二层，再隐藏 Upper 可看一层。Ground/EntryDoor 的枢轴位于门铰链，可绕本地 Y 轴向外旋转约 90°。室内门洞开放，阳台门为独立整组，未绑定开门脚本、寻路或角色控制器。
- 共 49 个网格、31 个静态 MeshCollider、492,834 个三角形。庭院植物占 272,920 个，室内镜头可关掉 Garden/Planting。家具按房间和功能分组，部分小件共用网格。桌椅等按静态陈设处理。
- GLB 具有相同的分层和三角形，随文件嵌入基础色及发光贴图，碰撞组件只在预制体中提供。预制体使用现有 URP Lit，复用 GearLabFloor 的材质序列化格式。外墙、室内表面与发光各用一套共用建筑图集中的对应区域，建筑颜色和发光图各 4096²，家具图集 2048²。图集 UV 岛有边缘扩展，当前关闭整图 mipmap，远距离细线可能闪烁。

## 复用依据

本工程 Tokyo_Street 场景里的住宅是街景外壳，JP_Apartment 是公寓布局。本次新建两层楼板、分区、楼梯和房间结构。比对 HypnoWorker、NTR Master、LoveRoom 和 LoveHotel 的资源目录后，选择能组合成家庭室内的 27 个原始网格。多次摆放和多材质子网格共 43 条记录。未引入原场景控制器、角色、任务、购买标记或存档数据。

- HypnoWorker 的 sharedassets0 提供客厅茶几与吊灯。按实际尺寸换算轴向和尺度。灯具子网格共用同一基础色材质。
- NTR Master 的 sharedassets5 与 level5 提供沙发木架、坐垫、靠背、靠枕、搭毯、餐桌椅、厨电、餐具、洗衣机、龙头、卫浴、书籍、笔记本及床头软装。沙发按原节点矩阵组合后适配客厅宽度。餐桌按同名材质匹配。sharedassets6 的 Bed_Blanket01 引用 sharedassets5 的材质 31 与底图 153，适配三张床。
- 保留原三角面和法线，按场景变换、比例和坐标系转换。原 UV 重映射到家具图集，源基础色按槽采样，缺少基础色图的屏幕、玻璃、毛巾等使用统一蓝灰色。原有法线贴图、光滑度图、透明混合、专用反射和烘焙灯光未逐项复现。窗帘、床体与被褥、和室茶桌、坐垫和柜体按户型补建。
- [复用明细](reuse.csv)记录每个网格的来源、文件、ID、子网格、材质、纹理及放置参数。坐标按生成器 X 向右、Y 向屋后、Z 向上记录。rendererGO 为空表示按网格及材质匹配。床尾毯对应 level6 节点 1056。

## 静态验证

[verify.py](verify.py) 回读 GLB、Unity YAML、三角索引、法线、UV、变换及资源引用。入户门按开启状态排除门扇，16 级台阶中心最小净空约 2.146 米。900 个主要路线中心点通过竖向检查，未做胶囊体运动或实机灯光测试。

制作顺序为 furniture.py、surface.py、export.py、verify.py。house.py 和 interiors.py 定义室内外结构，preview.py 输出静态视角。使用项目已有 UnityPy，只读访问原包，另用 NumPy、Pillow、trimesh、embreex 与 PyYAML。制作和校验工具保留在 D 盘，预制体与 GLB 不依赖 Python。
