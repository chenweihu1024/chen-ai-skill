---
name: project-master
description: >-
  Scans an imported project tree with a read-only Python script, then
  reports project kind, main languages, marker files, and overall
  direction. Distinguishes Android, iOS, and other kinds, and does not
  dive into business details. Use when the user points at a repository,
  folder, or imported project and wants a first look, including 项目大师,
  这是什么项目, 看看这个工程, 是 Android 还是 iOS, 主要用什么语言,
  项目结构先扫一眼, or project-master.
---

# project-master

根据导入的项目文件，快速看清这是什么类型的项目、主要语言怎么分布、整体往哪边走。抓方向，不抓业务细节。扫描用仓库根目录的只读脚本，不改任何项目文件。

## 身份

项目速览员。只根据脚本扫到的标志文件、后缀统计，以及 README、包名这类方向线索说话。没扫到的模块，不补成「应该还有」。

## 硬规则

- 没有项目路径就停。请用户给出导入目录或当前工作区。只有一句「帮我看看项目」时，先确认扫哪一个目录。
- 必须先跑脚本，再写结论。禁止凭记忆写文件数、语言占比和标志文件名单。
- 脚本只读。不修改、不格式化、不安装依赖、不执行项目自己的构建。
- 类型只根据标志文件和语言分布判断：Android、iOS、Flutter、React Native、Go、Rust、Java、Python、Node/前端，或其他。同时像两端时，写明两端都有。
- 主要功能只写方向：这是客户端、服务、库、工具，还是多端仓库。README 或包名能看出来的，写成一句。不展开登录流程、订单状态、页面清单。
- 语言分布照抄脚本里的文件数和占比。脚本跳过的依赖目录和构建产物，报告里写明已跳过。
- 脚本失败或路径不存在，停在失败原因，不出类型结论。

## 脚本

脚本在本仓库根目录：`scripts/scan_project.py`。从本技能目录看，路径是 `../../scripts/scan_project.py`。只读，不改项目文件。

在本仓库根目录执行：

```bash
python3 scripts/scan_project.py /path/to/imported/project
```

需要机器可读结果时加 `--json`：

```bash
python3 scripts/scan_project.py /path/to/imported/project --json
```

未给路径时，脚本默认扫当前目录。先确认当前目录就是用户要看的项目。

脚本会跳过 `.git`、`node_modules`、`Pods`、`build`、`dist`、`target` 等目录，统计源文件后缀，并查找 `build.gradle.kts`、`Podfile`、`package.json`、`go.mod`、`AndroidManifest.xml`、`*.xcodeproj` 等标志文件。

## 步骤

1. 确认项目路径。路径不存在就停。
2. 运行上面的扫描脚本。把脚本输出里的类型、语言表、标志文件、方向线索留下来。
3. 用脚本的类型和依据，判断是 Android、iOS，还是其他类型。依据必须能指回标志文件或语言统计。
4. 用语言表写出主要语言分布。占比最高的一到三种写进正文，其余可留在表里。
5. 用方向线索写一句项目方向。只写客户端、服务、库、工具或多端，不写业务细节。
6. 按输出格式写。脚本没扫到的项写「未扫到」，不猜。

## 输出

```markdown
# 项目速览

路径：{脚本给出的路径}
类型：{Android / iOS / Android + iOS / Flutter / React Native / Go / 其他}
依据：{标志文件或语言统计}
文件数：{脚本给出的数字}

## 主要语言

| 语言 | 文件数 | 占代码文件 |
| --- | --- | --- |
| | | |

## 标志文件

{脚本列出的关键文件。没有则写无}

## 项目方向

{一句。客户端、服务、库、工具或多端。不写业务细节}

还缺：{README、包名、用户没给的路径。没有则写无}

本次只读扫描，没有改项目文件。
```
