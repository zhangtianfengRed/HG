# Seleka-san 资源接入说明

查原包、材质、贴图和补图步骤见 [服装来源索引](服装来源索引.md) 和 [逐槽明细](服装资源明细.csv)。

运行 Unity 2022.3.62f3 工程 recreation/Recovered 中的 Assets/GearLab.unity。如果已在 Play，停止后刷新资源并重新运行。

## 前作玩家

### 已恢复的选择操作

直接进入“动作轮盘”，选择 1–4 号快捷槽，再点击原版扇区。点击已分配的槽可查看动作参数。“动作”列表包含完整 13 条记录，可按中文、日文、英文、语言键或编号检索已有字段。轮盘只使用普通和移动两类共 8 个动作。外套顺序按钮依次显示配置 1、3、6，重新点击从 1 开始。后摆及场景互动仍是独立记录。轮盘按原配置的开放等级排序，检查室忽略进度。排序方向、同级顺序及鼠标点击交互属于预览实现。

“已选”展示本次装备组合和快捷槽。鞋、袜、发型各自单选，通用装备和彩绘按编号切换。状态只存在于当前页，重新扫描或离页清空。装备选择和动作参数检查不驱动本体，不写存档。尚未接入真实玩家网格或动作片段。价格和效果按原表展示。

[轮盘贴图来源](validation/player/Seleka轮盘来源.csv) 记录原始路径、对象编号和 SHA256。复查原始逻辑见 [玩家资源定位](../seleka-san/analysis/玩家资源定位.md) 和 [39 个指令位置](../seleka-san/evidence/player-input-code.csv)。控制代码见 [SelekaControls.cs](recreation/Recovered/Assets/Restored/SelekaControls.cs)。

独立入口为 GearLab → 前作玩家。当前有 [62 条装备选项](validation/player/Seleka玩家装备.csv) 和 [13 条动作记录](validation/player/Seleka动作.csv)，可按类别、名称、ID、语言键搜索。列表显示配置来源对象和偏移，不将 ID 自动绑定到同名渲染器或片段。输入来自玩家配置表，未载入真实玩家网格。 [配置索引](recreation/Recovered/Assets/Resources/SelekaPlayerIndex.json) 与 [适配代码](recreation/Recovered/Assets/Restored/SelekaPlayerSource.cs) 分开维护。

**当前缺口**　[源项目加载证据](../seleka-san/analysis/玩家资源定位.md) 已核对启动回调和文件编号。原始 -265379604 为 138,715,574 字节，不能直接用 UnityFS 读取。D:/rev 下按对象名和包名检索只找到 Manaka 的同名 models.bundle，未将其作为前作使用。SheableSoft 的本机 LocalLow 目录没有本作文件夹，定向检查个人 Unity 缓存没有发现同名包。未执行原作，未解密或修改安装包。无法据此断言其他位置没有备份。

### 只把单件装到当前角色

本轮原件接入数为 0。可读主包的全部网格、材质、纹理和可疑同名项见 [玩家资源定位](../seleka-san/analysis/玩家资源定位.md)。[单件核对表](validation/player/Seleka单件核对.csv) 记录源字段、编号、表内偏移和接入名。表中 51 行是查找目标，包含 48 个装备选项、穿戴外套和 2 个放置物。没有把它们计入实际资源清单。

- GearLab → 前作玩家 → 打开前作单件或整包可选标准 UnityFS 文件。也会查找 Assets/StreamingAssets/SelekaPlayer/models.bundle。没有可读取的原件时，此页保留原来的配置检查。没有把测试网格、其他作品的同名包或 NPC 部件拿来试穿。
- [单件适配器](recreation/Recovered/Assets/Restored/SelekaEquipment.cs) 支持仅含装备的包或 Assets/Resources/SelekaPlayer/Items/ 中的预制体。使用核对表的接入名或原语言键作为对象名，例如 Accessory_20、master_acce_pants、Stocking_104、Shoes_38 和 coatObject。名称为本工程约定。袜子单件要带对应网格和材质。Dildo 与 DroppedCoat 可单独从包中读取，也可放在 Assets/Resources/SelekaPlayer/，只用于放置。落地外套和穿戴外套相互独立。
- 如可读的 IngameSelestia 或 OutgameSelestia 存在，优先查找可解析的装备组件、数组及穿戴外套引用。脚本缺失时只识别符合接入约定且唯一的命名组。不能从组件类名还原缺失的引用。完整角色无需导入，未实例化前作人物。原有独立副本预览保留给整包部件及人形动作。
- 读取到单件后，按内衣、随身道具、服装配饰、鞋袜、放置道具分组，另有已穿戴列表。只创建临时渲染器。蒙皮按唯一骨名和绑定姿势数量检查，已有同名形变由衣物跟随身体。硬质道具须保留来源骨节点与局部偏移。缺少绑定、材质或不支持的着色器会中止该件，换鞋与换袜分别处理。换页保留，重新扫描、重置检查室或关闭会卸下。
- 以上功能只处理穿戴和陈列。尚未验证原件的骨名、绑定姿势、局部坐标、贴合度、材质和贴图完整性，也未复原前作道具交互、物理效果与玩家专用动画。原件到位后，先记录来源成员、PathID 与材质槽，再核对站姿、运动、换装和卸下。

### 验证

[单件隔离测试](validation/VerifySelekaEquipment.log) 使用自建三角形网格、无供体角色的测试包和测试用骨架。两轮验证了蒙皮和挂点随动、多渲染器、鞋袜共存、无效骨名与人物网格拒绝、错误换装保留旧件、落地道具切换和资源清理。83 个节点测试后保持原值。[单件面板](validation/SelekaEquipmentPanelTest.log) 在隔离编辑器窗口内用模拟点击验证 5 类、已穿戴、单件与全部卸下。主工程按现有编译参数通过 [C# 编译](validation/seleka-items-compile.log)，仍有既有警告。发布前后对比 [四项原始哈希](validation/mission-probe/protected-before.csv)，玩家、身体、Avatar 和 GearLab 场景均未改变。改动前的两份脚本备份在 validation/player/pre-items。未用实际前作单件运行主场景。

[面板测试](validation/SelekaPanelTest.log) 在 Unity 编辑器隔离窗口 390 × 700 内容区模拟了 4 × 8 次鼠标分配，32 次均命中目标。未人工对照主场景显示。[选择测试](validation/VerifySelekaPlayer.log) 覆盖 30 种鞋袜组合、8 个发型、通用装备开关和快捷槽。另一个模型加载测试使用测试三角网格和已有测试用人形片段构造四个同名模拟对象，检查 75 条配置、两类绑定、两个陈列对象、动作、两次载入与 83 个源节点不变。测试包仅在 validation/BindProbe/PlayerAdapterOutput。主工程未发布任何样例模型。[主编译日志](validation/seleka-player-compile.log)、[接入哈希](validation/player/Seleka接入文件.csv) 和 [任务试穿回归](validation/VerifyMissionsPlus.log) 可复查。按以下顺序从项目根目录复测，配置脚本只更新隔离副本。

~~~powershell
& "$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe" -X utf8 analysis/seleka_player_index.py
& "$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe" -X utf8 analysis/seleka_items_index.py
Copy-Item recreation/Recovered/Assets/Restored/SelekaControls.cs validation/BindProbe/Assets/
Copy-Item recreation/Recovered/Assets/Restored/SelekaEquipment.cs validation/BindProbe/Assets/
Copy-Item recreation/Recovered/Assets/Restored/SelekaPlayerSource.cs validation/BindProbe/Assets/
Copy-Item recreation/Recovered/Assets/Restored/MissionsPreview.cs validation/BindProbe/Assets/
Copy-Item analysis/VerifySelekaPlayer.cs validation/BindProbe/Assets/Editor/
& D:/unity/Editor/Unity.exe -batchmode -quit -projectPath "$PWD/validation/BindProbe" -executeMethod VerifySelekaPlayer.Run -logFile "$PWD/validation/VerifySelekaPlayer.log" | Out-Null
Copy-Item analysis/VerifySelekaEquipment.cs validation/BindProbe/Assets/Editor/
Copy-Item analysis/SelekaEquipmentPanelTest.cs validation/BindProbe/Assets/Editor/
& D:/unity/Editor/Unity.exe -batchmode -quit -projectPath "$PWD/validation/BindProbe" -executeMethod VerifySelekaEquipment.Run -logFile "$PWD/validation/VerifySelekaEquipment.log" | Out-Null
& D:/unity/Editor/Unity.exe -batchmode -quit -projectPath "$PWD/validation/BindProbe" -executeMethod SelekaEquipmentPanelTest.Run -logFile "$PWD/validation/SelekaEquipmentPanelTest.log" | Out-Null
Copy-Item analysis/SelekaPanelTest.cs validation/BindProbe/Assets/Editor/
& D:/unity/Editor/Unity.exe -batchmode -quit -projectPath "$PWD/validation/BindProbe" -executeMethod SelekaPanelTest.Run -logFile "$PWD/validation/SelekaPanelTest.log" | Out-Null
~~~

## 前作 NPC

- 「前作 NPC → 服装与发型」按来源角色归组。筛选整套、上装、下装、鞋履、发型、装饰或内衣。发型试穿期间隐藏角色的 Hair 节点，卸下或重置后恢复。内衣来源为 Goth3 的 Base_underwear。部分整套自带鞋子或其他布料。
- 「前作 NPC → 动作与道具」可播放 16 段人形动作，单独陈列两种售货机、三种门铃、一张公园长椅，点击停止或重置清理。道具仅陈列，动作不驱动购买、开门或其他游戏逻辑。
- 共 74 个可试穿组合，包含 54 个不同网格、61 份材质（含道具）和 47 张纹理。26 套整装或其他、14 上装、6 下装、5 鞋、15 发型组合（8 网格）、7 装饰组合、1 内衣。不同材质共用同一适配网格。未给主角装备 ID 绑定同名 NPC 模型。

## 证据和限制

来源为相邻项目 seleka-san/input 中 Unity 2022.3.62f2 的 data.unity3d，SHA256 EDF4532C3225A300FA0CF6E0161FED8E5DDE768832E3CB49913103156E67DC1F。可读的 NPC 使用 31 或 38 骨架。由绑定姿势中的髋、头和上臂建立坐标基准，按目标体型分段缩放，采用表面权重与形变转移。头发和装饰刚性跟随头骨，未转移发束物理。复合身体网格只提取可分离的衣物子网格。材质以 Standard 重建，保留可读主贴图和底色，9 个未关联主贴图的材质使用颜色。外观、裙摆和动态穿模未逐件验证。

62 条主角配置表见 Assets/SelekaSource/wardrobe.csv。其中有 37 个通用选项、10 个袜类、3 个鞋类、8 个发型和 4 个彩绘。原配置含“无”选项。没有可核对的主角预制体引用，不将配置当作已移植的主角装备。StreamingAssets 中数字命名文件未解析。能与当前骨架匹配的 16 段动画属于主包角色动作，未找到可确认的主角专用换装、穿脱或道具使用动画全集。门的非人形片段单独保存在 Assets/SelekaSource/Clips，播放角色动画时不会调用原作事件。

## 文件和验证

- Assets/SelekaSource/SourceIndex.json 对应提取对象、材质、网格、动作和来源路径，另有主角表、NPC 部件与贴图表、场景交互点表。validation/seleka-assets.csv 记录文件 SHA256。
- Assets/Resources/SelekaPack 包含 Clothes、Meshes、Materials、Motions、Props。原始静态导出在 extracted/SelekaStatic/ExportedProject，不要直接把该工程的脚本导入主工程。
- analysis/seleka_export.ps1、seleka_stage.py、SelekaBuild.cs、seleka_rig.py、VerifySeleka.cs、seleka_publish.py 记录导出和适配流程。在隔离副本中使用，发布脚本拒绝覆盖已发布目录。
- 验证工程 validation/BindProbe 只载入目标骨架的必要节点、身体网格与 Avatar 副本。重跑命令如下。
    
    & D:/unity/Editor/Unity.exe -batchmode -quit -projectPath "$PWD/validation/BindProbe" -executeMethod VerifySeleka.Run -logFile "$PWD/validation/seleka-final.log"

验证仅在一个采样时刻检查每个装备和每段动作的组合。检查网格非空和大小、骨骼名称、材质槽，不代表观感无误。主工程场景手动试穿、发型回退、原有角色控制与动作同时运行仍需实机确认。

玩家商店配置和等级开放动作请查 [玩家装备与动作解锁](玩家装备与动作解锁.md)。本页已有服装来自 NPC，不能视为已找到主角装备。
