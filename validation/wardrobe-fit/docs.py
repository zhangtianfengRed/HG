from body import *
import shutil
def edit(f,changes):
    p=P/f if isinstance(f,str) else f
    old=p.read_bytes()
    content=text(p)
    for a,b in changes:
        assert a in content,(f,a)
        content=content.replace(a,b,1)
    dst=Z/'before'/p.relative_to(P.parent)
    dst.parent.mkdir(parents=True,exist_ok=True)
    if not dst.exists():shutil.copyfile(p,dst)
    p.write_text(content,encoding='utf-8-sig' if old.startswith(b'\xef\xbb\xbf') else 'utf-8')
def add(p,section,other=[]):
    title=text(P/p if isinstance(p,str) else p).splitlines()[0]
    edit(p,[(title,title+'\n\n'+section.rstrip())]+other)
add('Roxanne接入说明.md',"""## 原配角色 Roxi
本页默认使用主角 Roxi 的试穿副本。主角身体和脸独立存放在 `Assets/StreamingAssets/Roxanne/Native`，基础发型为 Base_Hair。点“隐藏外衣”检查贴身层，点“切回现有角色”对照旧版 Manaka 副本，保留单件、套装和配色。原玩家和骨架不变。
[角色与测量说明](validation/wardrobe-fit/README.md) · [原始网格](validation/wardrobe-fit/Roxanne-native.csv) · [新增材质](validation/wardrobe-fit/Roxanne-materials.csv) · [新增贴图](validation/wardrobe-fit/Roxanne-textures.csv)
按 [ShoesLogic](../roxanne/analysis/refs/ShoesLogic.cs.txt) 还原 22 双鞋的鞋跟数值，5 个袜类部件参与联动。377 个穿戴和随身部件使用原配网格，另 136 个地面部件沿用原文件。ThighHighs 和部分拉下状态仍有几何风险，实际画面和移动待验证。""",
[('排除路人、AI、人形本体、脸和脚本','排除路人、AI 和脚本，主角身体和脸仅用于本页原配角色'),('[网格记录](../roxanne/evidence/meshes.csv)','切回现有角色时使用的[网格记录](../roxanne/evidence/meshes.csv)')])
add('HypnoWorker接入说明.md',"""## 原配角色 Emma
本页默认使用女主 Emma 的 Milltina 试穿副本和 wolf 发型。角色、脸、衣物网格在 `Assets/StreamingAssets/HypnoWorker/Native`。点“隐藏外衣”检查贴身层，点“切回现有角色”对照旧版 Manaka 副本。装备和配色随角色切换保留。单独选整套时会替换相冲突的默认衣物。
[角色与测量说明](validation/wardrobe-fit/README.md) · [原始网格](validation/wardrobe-fit/HypnoWorker-native.csv) · [新增材质](validation/wardrobe-fit/HypnoWorker-materials.csv) · [新增贴图](validation/wardrobe-fit/HypnoWorker-textures.csv)
280 个部件使用原配试穿骨架，其中 16 个护士装部件从 Shinano 适配。17 双鞋和 16 个袜类部件共用足姿。鞋跟权重来自静态拟合。基础 bra、部分鞋袜、卷袖、裙腰和护士上装仍有风险。原始身形和衣物局部收缩分别处理，未改 Manaka 身体。""",
[('排除了源人物身体、脸、街道行人、NPC、男方、店员及只有场景级引用的资源。','女主身体和脸单列为原配试穿角色。排除了街道行人、NPC、男方、店员及只有场景级引用的资源。')])
edit('服装来源索引.md',[('| GearLab 入口 |',"""**Roxanne 和催眠试穿默认分别使用 Roxi 和 Emma。** [原配角色、贴合复查与回查路径](validation/wardrobe-fit/README.md) 记录 657 个穿戴或随身部件及两套独立骨架。用“隐藏外衣”检查内层，点“切回现有角色”对照同一搭配。按[逐件测量](validation/wardrobe-fit/fit-results.csv)中的 part 查各自 Native/rig.json 和 Native/meshes.rxb。原配角色皮肤与脸查 Native/look.json，贴图先按 ID 查上层 catalog.json，再查 Native/textures.rxb。原兼容模式按同一部件 ID 查上层 meshes.rxb，摆放物仍在上层。

| GearLab 入口 |"""),('HypnoWorker V1.4 女主套装','HypnoWorker V1.4 女主 Emma、套装'),('| Roxanne | 主角衣柜','| Roxanne | 主角 Roxi、衣柜')])
for s,name,n,links in [('Roxanne','Roxi',377,61),('HypnoWorker','Emma',280,63)]:
    root=P.parent/s.lower()
    add(root/'STATUS.md',f"""2026-12-27 · GearLab 本来源页默认启用 {name} 独立试穿角色。{n} 个穿戴和随身部件在 Native 子目录中按各自骨骼表加载，{links} 个关节读取现有试穿副本姿势。原绑定版本可在页内切回。[测量、材料和限制](../secret-flasher-manaka/validation/wardrobe-fit/README.md) 已登记。清单已包含新资源，主角和场景四项哈希通过。新增复查命令在 ../secret-flasher-manaka/validation/wardrobe-fit 运行 `python -X utf8 check.py --live` 和 `python -X utf8 area.py --live`。只做静态检查，未编译或运行。""")
edit('STATUS.md',[('# Secret Flasher Manaka · 2026-12-25','# Secret Flasher Manaka · 2026-12-27'),('## 当前 · 两个新来源已写入 GearLab',"""## 当前 · 两套原配试穿角色

Unity 2022.3.62f3 主工程的 GearLab 中，Roxanne 默认使用 Roxi，催眠试穿默认使用 Emma。切回现有角色时保留装备和配色，动作停止。新增“隐藏外衣”方便检查内层。衣服使用各自的骨骼表，动作从原有移动副本映射。真实 Player、身体、Avatar 和 GearLab 场景四项 SHA-256 不变。没有另建工程。入口见 [试穿说明](validation/wardrobe-fit/README.md)、[逐件测量](validation/wardrobe-fit/fit-results.csv) 和 [主工程回读](validation/wardrobe-fit/live-check.json)。

- 657 个穿戴及随身网格、4 个身体和脸部网格已核对，另有 136 个地面部件。300 个服装部件中 275 个做过局部间距或三角面修正，9 个贴身部件重算衣物权重。39 双鞋和 21 个袜类部件按来源分开联动。检查 382 组组合的站立与合成屈腿姿势，未测衣物互相遮挡。
- 104 个胸衣、内裤、鞋靴和袜类网格按同一采样规则共 1,052,764 个点，估计向内超过 1.5 毫米的点由 23,123 降到 3,194。这是几何筛查。Emma 基础 bra、部分鞋袜、袖口、裙腰、护士上装及 Roxi 的 ThighHighs 和部分状态件仍有风险。静态核对了 4 个 C# 文件语法、网格、形变、材质贴图、动作包和原角色基线。按用户要求没有编译或运行 Unity，画面与动作效果未验证。
- 后续在 validation/wardrobe-fit 中用带 numpy 和 tree_sitter 的 Python 执行 `python -X utf8 check.py --live` 与 `python -X utf8 area.py --live`。对照 [分姿势复查](validation/wardrobe-fit/area-risk.csv) 和 [鞋袜组合](validation/wardrobe-fit/shoe-sock.csv) 优先检查上述风险件。不要覆盖原角色。

## 两个来源的初次接入""")])
print('docs updated')

