# Secret Flasher Manaka

主工程位于 [recreation/Recovered](recreation/Recovered)，使用 Unity 2022.3.62f3。克隆前安装 Git LFS，克隆后执行 `git lfs pull` 获取大文件。打开项目之前请核对 [包清单](recreation/Recovered/Packages/manifest.json) 和 OpenUnity.cmd 中的本机 Unity 路径。

## 文档入口

- [进度和已知问题](STATUS.md) · [项目规则](AGENTS.md) · [工作区规范](docs/工作区规范.md)
- [美术基准与后续接入](渲染/美术基准与后续接入.md) · [美术资源复用规范](docs/复刻项目美术资源复用规范.md)
- [服装来源](服装来源索引.md) · [逐槽明细](服装资源明细.csv) · [玩家装备与动作解锁](玩家装备与动作解锁.md)
- [游戏分析与重现手册](docs/游戏分析与重现手册.md) · [状态模板](docs/STATUS模板.md)

## 目录说明

analysis 存放分析和处理脚本，evidence 存放证据，extracted 存放导出资料，validation 存放检查脚本、记录和历史快照。input/source.txt 记录原始输入位置。历史文档中的 D 盘路径、其他来源项目和外部工具依赖原工作区布局。Unity 导入缓存、日志、个人设置和临时目录由 .gitignore 排除。
