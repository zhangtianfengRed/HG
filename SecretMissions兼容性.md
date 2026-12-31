# Secret Missions 与 Manaka 角色兼容性

GearLab → 任务试穿直接浏览玩家衣柜、道具和全部 259 个玩家控制器关联片段。另见 [玩家装备与动作解锁](玩家装备与动作解锁.md)。本报告路径从 secret-flasher-manaka 根目录起算。源项目 [整理说明](../secret-missions/analysis/整理说明.md)、[衣柜](../secret-missions/analysis/衣柜.csv)、[模型与挂点](../secret-missions/analysis/模型与挂点.csv) 和 [动画片段](../secret-missions/analysis/动画片段.csv) 均可按 ID 追查。

## 当前入口和范围

在 Unity 2022.3.62f3 Windows 编辑器打开 Assets/GearLab.unity，进入播放模式，选择“任务试穿”。不需购买、不导入来源存档。所有穿戴、挂点、表情和动作均在临时副本上处理。离页释放副本及两个动作包，恢复相机遮罩。

### 任务试穿中移动

在衣柜穿好后，焦点放在 Game 窗口即可操作，无需切换模式。WASD 移动，左 Shift 加前进跑步，C 或左 Ctrl 蹲行，右键拖动环视，滚轮调距离，Tab 可隐藏面板。输入动作搜索词时暂时停止移动，回车或点击输入框外恢复。按方向键移动或蹲下可结束姿势预览。若当前有尚未到达切换标记的穿脱请求，会立即落实本次穿脱，回到当前步态。表情可以与移动同时显示。离开任务试穿仍会清除本页试穿件。

[GearLab](recreation/Recovered/Assets/Restored/GearLab.cs) 沿用 [PlayerLocomotion](recreation/Recovered/Assets/Restored/PlayerLocomotion.cs) 的碰撞、速度与输入。向侧面或后方移动时启用 [原角色控制器](recreation/Recovered/Assets/DecryptedBundle/AnimatorController/Player.controller) 的 StrafeTree / StrafeCrouchTree。[试穿副本](recreation/Recovered/Assets/Restored/MissionsPreview.cs) 在 LateUpdate 复制角色根节点位置与旋转、骨骼局部姿势。摄像机跟随玩家，地面与已放置的物件保持在原处。试穿页临时将原 Animator 的可见性设置改为 AlwaysAnimate，使被相机隐藏的角色继续计算动画。退出时还原剔除方式、横移状态与相机遮罩，不改原有骨骼、Body、Avatar、预制体或场景。此操作是检查室的功能，未重建来源游戏的任务流程。

| 页签 | 操作与边界 |
|---|---|
| 衣柜 | [65 条玩家配置](validation/player/Missions玩家衣柜.csv) 中 62 个 ID 有穿戴引用，合计 64 个部件。浴袍和厚框眼镜各含两个部件。按原槽位处理替换，鞋与袜可同时穿。另有 9 个发型发饰节点、6 个兔装节点、5 个泳装附加节点、6 个其他玩家节点。Apple Hair 和 Bob Hair 按来源父节点分别组合 5 件和 2 件。附加节点没有单独商品关联。已穿页可全部卸下。 |
| 穿脱 | 7 件有成对的穿脱片段，按原事件切换 14 次。其他衣物使用直接显隐。 |
| 道具 | 3 个可挂载部件包括手机与两款道具，加上衣柜共 93 个穿戴部件。地面和手持共 75 个部件，含 66 个掉落部件对应 64 个 ID、7 个手持衣物及 2 个独立模型。手持衣物居中放在副本右手，地面模型按包围盒落地，属于展示位置。 |
| 动作 | 首批 30 段加 185 段人形动画，另有 1 个右臂姿势和 1 条道具位移演示。动作默认打开特殊互动，40 个条目支持中文、原名、状态、ID 搜索。衣物穿脱另列。可慢放，普通动作可手动循环。没有移植完整任务、家具、碰撞或交互状态机。 |
| 表情 | 42 段独立表情按来源通道对应目标同名形变，用 30 Hz 采样。5 段缺少部分汗滴或牙齿通道。对照 [原曲线记录](validation/mission-probe/face-report.txt) 和 [Face.json](recreation/Recovered/Assets/Resources/MissionsPlus/Face.json)。原人形片段中附带的额外形变不保证同步。 |

来源控制器为 StarterAssetsThirdPerson。部件索引见 [Wardrobe.json](recreation/Recovered/Assets/Resources/MissionsPlus/Wardrobe.json)，动作索引见 [Clips.json](recreation/Recovered/Assets/Resources/MissionsPlus/Clips.json)，程序见 [预览](recreation/Recovered/Assets/Restored/MissionsPreview.cs) 及 [衣柜](recreation/Recovered/Assets/Restored/MissionsWardrobe.cs)。没有把 NPC 网格补进玩家列表。

### 道具显隐与未匹配通道

- 原右手模型 level2:3196 的相对路径校验值 1304357220 与 sharedassets1.assets 中 366、553、554、611、612 的显隐轨道一致。按原关键帧同步，可用“放置”或“取回”查找。[提取脚本](analysis/sm_prop_tracks.py) 也保留发型分组。
- sharedassets1.assets:503 的位移路径 3550333036 和显隐路径 1434118621 未匹配。现有 Armature/Hips/Vibrator 的路径值为 1460424024。仅将原 Z 曲线的相对位移应用到 level2:3388 的一次性展示网格，约 0.0833 秒、6.50 毫米。界面标为近似预览，不应用原身体通道。可选循环观察。
- [几何提取](analysis/sm_expand.py)、[拟合](analysis/MissionsExpandBuild.cs)、[额外片段](analysis/sm_more_clips.py)、[面部曲线](analysis/sm_face.py) 在隔离工程中准备。重建目录时最后运行 sm_prop_tracks.py 以恢复显隐轨道和发型组。sm_publish_plus.py 用于初次发布，拒绝覆盖已有资产。查贴图见 [来源索引](服装来源索引.md)。

### 移动验证与复测

用户希望避免例行启动隔离工程。以下命令只记录本轮已完成的测试。复用 validation/BindProbe 的试穿资源和测试骨架，单独在副本中采样主工程 Female_Walk_Forward，使用指定的位移和转向输入。测试不更改主场景。只涉及本次改动的 [四份运行脚本校验](validation/mission-probe/movement/applied.csv) 与改动前备份在 validation/mission-probe/movement。验证项目中的动画副本只用于测试，不增加运行时资源。

~~~powershell
$root="$PWD/validation/BindProbe"
Copy-Item 'recreation/Recovered/Assets/Restored/MissionsPreview.cs','recreation/Recovered/Assets/Restored/MissionsWardrobe.cs' -Destination "$root/Assets/"
Copy-Item 'analysis/MissionWalkRigCheck.cs' -Destination "$root/Assets/Editor/"
Copy-Item 'recreation/Recovered/Assets/DecryptedBundle/AnimationClip/Female_Walk_Forward.anim' -Destination "$root/Assets/MoveCheckWalk.anim"
& D:/unity/Editor/Unity.exe -batchmode -quit -projectPath $root -executeMethod MissionWalkRigCheck.Run -logFile "$PWD/validation/MissionWalkRigCheck.log" | Out-Null
Select-String -Path validation/MissionWalkRigCheck.log -Pattern 'MISSION RIG PASS|Exiting batchmode|Exception:'
~~~

[走路片段实测](validation/MissionWalkRigCheck.log) 通过 48 帧位置、旋转、足部、鞋子网格、鞋袜与发饰穿戴、穿脱中断、原地预览、剔除恢复和前作独立预览隔离检查。[回归](validation/VerifyMissionsPlus.log) 通过 93 件穿戴、75 件道具或展示、9 款配色、229 个新增片段和原有 30 个片段、14 次穿脱切换。未在主场景人工按键或观察画面。完整场景测试另有 [复制脚本](analysis/stage_mission_movement.py) 和 [Play Mode 检查](analysis/MissionMovementCheck.cs)，本次因持续高磁盘负载停止了复制，未运行该检查。已打开主工程时勿启动第二个编辑器访问同一项目目录。

### 隔离复测

从项目根目录执行下列命令。验证场景用精简骨架和目标面部网格，未保存主场景。测试脚本 [VerifyMissionsPlus](analysis/VerifyMissionsPlus.cs) 会继续执行首批验证。

~~~powershell
Copy-Item recreation/Recovered/Assets/Restored/Missions*.cs validation/BindProbe/Assets/
Copy-Item analysis/VerifyMissionsPlus.cs validation/BindProbe/Assets/Editor/
& D:/unity/Editor/Unity.exe -batchmode -quit -projectPath "$PWD/validation/BindProbe" -executeMethod VerifyMissionsPlus.Run -logFile "$PWD/validation/VerifyMissionsPlus.log" | Out-Null
& "$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe" -X utf8 analysis/outfit_index.py
~~~

[隔离日志](validation/VerifyMissionsPlus.log) 验证 93 个穿戴部件的骨骼归属和网格范围、75 个道具与陈列部件、9 种配色、229 个追加条目及 5 段手持切换。42 个表情中 38 个在 0.1 秒能测到非零形变。复测覆盖原 83 个节点不变、14 个切换点、1,470 次采样和重新进入。主工程 C# 编译通过。[扩展哈希](validation/mission-probe/plus-assets.csv) 含 427 个文件。没有逐件人工检查主场景的动态贴合、穿模、色彩及 UI。

## 证据和范围

- 来源为 D:/rev/projects/secret-missions/extracted 中的 level2、sharedassets0/1/2.assets。原件 Secret Missions_Data/data.unity3d 的 SHA256 见 [输入清单](../secret-missions/evidence/input.csv)，为 01BCD8E4CD58E33BB836F54076342E56EB8DF509F92B974FD728258B2399352C。来源与验证编辑器均为 Unity 2022.3.62f3。检查使用现有静态数据，未执行来源游戏或脚本。
- 来源 Animator level2:4242 使用 EyoGameReadyAvatar，目标为 ManustiaAvatar。目标副本 validation/BindProbe/Assets/SelekaTestRig.prefab 来自 Player，保留身体骨架，已去掉控制器和业务脚本。用 [实际骨权重](validation/mission-probe/weights.csv) 与骨架对照，另查完整 Player 节点名。CSV 中贴图相对 ../secret-missions/analysis，空白表示原目录未关联。
- [绑定姿势测量](validation/mission-probe/proportions.txt) 对比 Eyo_stocking（sharedassets0.assets:443）197 个绑定矩阵与目标身体的 78 个绑定矩阵。以 Hips 到 Head 距离归一化，左大腿骨段长分别为 0.824 和 0.933，左小腿为 0.900 和 0.990。整体缩放不能同时匹配各关节。数值是绑定姿势比例，不能直接当作身高或衣服缩放参数。

## 衣服

源表“穿戴”有 64 个模型节点，含多个部件和配件。主数组有穿戴引用的配置为 62 条。节点数和套装数不可混算。

| 类别 | 节点数 | 处理建议 |
|---|---:|---|
| 实际带权重的骨骼都能按名称找到 | 37 | 先试长筒袜、作战靴、运动鞋、牛仔长裤、连帽衫。先校正位置、比例与绑定姿势，再检查动态贴合 |
| 有目标缺失或异名的权重骨 | 20 | 白衬衫有飘带，百褶裙有裙摆骨，夹克有扭转骨和裙骨。逐类映射或保留服装附属骨 |
| 单骨挂点 | 3 | 眼镜、贝雷帽挂 Head，双肩包挂 Chest。各自每个顶点都只有同一个骨索引 |
| 无蒙皮 | 4 | 飞行员墨镜、口罩和厚框眼镜的两个部件需定位挂点 |

原始骨架和绑定信息来自序列化文件，不能只使用 OBJ。适配应仅改衣物及其独立附属骨，不修改本体。本次试穿 7 件的主贴图已比对，未验证全部动态穿模、物理和材质观感。

## 动作和事件

从主角控制器关联的 259 段中选取换装 20、外套开合 6、拾取与携带 4。按源 CSV 验证 30 个片段二进制的 SHA256，使用 Unity 生成的 30 个空动画槽制作测试包，仅含 AssetBundle 和 AnimationClip。关闭事件、根运动和原控制器，每段分别在目标副本新实例上用 PlayableGraph 采样 21 次，时间为 0 到片段长的 20/21。

[采样表](validation/mission-probe/sample.csv) 和 [Unity 日志](validation/mission-Test.log) 显示 30 段均为 Humanoid。27 段有骨骼相对首帧旋转超过 1 度。Clothes Hold、Small Clothes Hold、Hold Hoodie 为约 1/60 秒的定姿。changedBones 为相对初始姿势的变化，animatedBones 为相对第一采样点的变化。手部位移只供检查运动存在，未测手和物体之间的接触。

[原始事件明细](validation/mission-probe/events.csv) 保留时间、名称和参数。例如 Shirt Dress New 在 0.36667 秒有 OnDressDone，2.63333 秒有 OnRemovalAnimationEvent。Gathering Animation New 在 1.4 秒有 OnPickupAnimationEvent。事件名不能单独证明节点的显隐逻辑。Hold Hoodie 还含一条 SkinnedMeshRenderer 绑定，需复核目标路径。原游戏事件不执行。独立预览按标记切换可见性，未实现手部 IK、拾取交互和外套形变。

白衬衫、百褶裙、胸衣、内裤、运动鞋、长筒袜、复古夹克这 7 条配置同时给出穿戴、手持和掉落模型。首批只使用穿戴模型，扩展版另在道具页展示手持和落地预制体。

## 重测

在项目根目录运行。隔离工程启用内置 com.unity.modules.assetbundle，编辑器脚本为 [SMCompat.cs](analysis/SMCompat.cs) 的副本。主工程只放入已核对的 30 段动画容器副本和试穿资源。

~~~powershell
$env:PYTHONPATH='D:/rev/tools/python-unity'
$py="$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe"
& $py -X utf8 analysis/sm_weights.py
& $py -X utf8 analysis/sm_proportions.py
& D:/unity/Editor/Unity.exe -batchmode -quit -projectPath "$PWD/validation/BindProbe" -executeMethod SMCompat.Template -logFile "$PWD/validation/mission-Template.log" | Out-Null
& $py -X utf8 analysis/sm_pack_probe.py
& D:/unity/Editor/Unity.exe -batchmode -quit -projectPath "$PWD/validation/BindProbe" -executeMethod SMCompat.Test -logFile "$PWD/validation/mission-Test.log" | Out-Null
& $py -X utf8 analysis/sm_events.py
~~~


## 首批 7 件与 30 段的验证记录

Unity 2022.3.62f3 Windows 编辑器运行 Assets/GearLab.unity → 任务试穿。衣柜页可逐件试穿，运动鞋与长筒袜共存，衬衫与夹克互换。穿脱页按 OnRemovalAnimationEvent 的时间模拟 14 次显隐切换。动作 → 换装与拾取有 16 段待机、拾取、手持、开合等预览。穿脱显隐是预览选择，未验证原游戏完整回调行为。

Restored/MissionsPreview.cs 只复制必要的变换、可见渲染器和材质引用，自建 Animator，摄像机暂看第 30 层。预览不把源游戏脚本接入原角色。离页销毁副本并恢复相机。Resources/Missions 包含 Clothes、Meshes、Materials、Textures 和 Motions.bytes。动作包为同版本 Windows 格式，其他平台未验证。来源 [source.json](validation/mission-probe/source.json)，发布 [文件哈希](validation/mission-probe/assets.csv)。

analysis/sm_stage.py 按两套骨架的关节基准拟合衣物，analysis/MissionsBuild.cs 在隔离项目转移蒙皮和体型形变。未增加裙摆和飘带骨骼。主贴图来自源项目 analysis/textures，适配版使用 Standard。analysis/sm_publish.py 首发时拒绝覆盖已有目录。验证命令在本项目执行。

~~~powershell
& D:/unity/Editor/Unity.exe -batchmode -quit -projectPath "$PWD/validation/BindProbe" -executeMethod VerifyMissions.Run -logFile "$PWD/validation/VerifyMissions.log" | Out-Null
~~~

[验证日志](validation/VerifyMissions.log) 显示隔离源副本的 83 个变换不变、30 段动作、7 件衣物共 1,470 次 BakeMesh 检查、14 次标记前后切换和重新载入通过。BakeMesh 检查非空和范围，不保证视觉无穿模。[静态检查](validation/MissionsBuild.log) 复古夹克袖口仍有 6 个、运动鞋仍有 56 个疑似穿入采样点，其他五件该项为零。计数包含重复边，非独立穿孔数。主工程 Player.prefab、Selestia_body.asset、ManustiaAvatar.asset、GearLab.unity 与 [接入前哈希](validation/mission-probe/protected-before.csv) 一致。主场景 UI 和完整角色外观未人工实机测试。
