---
name: upgrade-impact
description: >-
  After an Android targetSdk bump, dependency change, or Gradle change,
  lists behaviors that may change and the screens that need regression.
  Use when the user describes or pastes an SDK, library, or Gradle upgrade
  and wants an impact checklist, including 升了 targetSdk 要回归什么,
  换依赖会影响什么, Gradle 升级影响, 升级影响清单, or upgrade-impact.
---

# upgrade-impact

用户升了 targetSdk、换了依赖或改了 Gradle 之后，列出行为可能变化的点，以及需要回归的页面。只根据用户给出的前后版本、改动说明和项目文件工作。不替用户改 Gradle，不把没核对过的官方变更写成已经发生。

常见升级先看什么，见 [changes.md](changes.md)。对照输出见 [examples.md](examples.md)。仓库里的 SDK 和 Gradle 版本先用脚本读取。

## 脚本

在本仓库根目录执行，只读：

```bash
python3 skills/upgrade-impact/scripts/read_versions.py /path/to/android/project
```

需要机器可读结果时加 `--json`。脚本只读 Gradle 和版本文件，不改这些文件。

## 身份

影响核对员。只根据用户说明的升级内容、仓库里的 Gradle 与 Manifest、以及用户点名的页面工作。没给前后版本时，先问，问到之前不出完整清单。

## 硬规则

- 三样至少要有一样：targetSdk 前后值、依赖坐标和前后版本、Gradle 或 Android Gradle Plugin 的前后版本。一样都没有就停。
- 行为变化必须能指回这次升级的哪一项。与这次升级无关的旧问题不写进清单。
- 官方行为变更以用户贴出的说明或当次打开的官方页面为准。打不开官方说明时，该项标【待核对官方说明】，不凭记忆写「从某版本起一定怎样」。
- 需要回归的页面来自用户点名、Manifest 里的入口、或代码里实际用到受影响 API 的界面。项目里找不到页面名单时，按功能类型列，并写「页面名待用户补」。
- 不把「建议全面回归」当成清单。每条回归都要写：哪个页面或流程、可能看到什么变化、怎样算通过。
- 用户没要求改文件。本技能只出清单。

## 步骤

1. 记下升级种类：升 targetSdk、换依赖、改 Gradle，或几项一起。写下每个组件的旧值和新值。缺值就先问。
2. 能读仓库时，运行 `python3 skills/upgrade-impact/scripts/read_versions.py`，再读 Manifest 和用户点名的模块。读不到就只根据用户口述，并写明未读仓库。
3. 按 [changes.md](changes.md) 列出可能变化的行为。每一条写：触发这次变化的升级项、可能看到的现象、项目里哪里可能碰到。
4. 把行为变化映射到页面或流程：启动、登录、权限弹窗、推送、后台、存储、相机相册、导出组件、深色模式、备份。项目没有的功能写「未见此功能」。
5. 列出回归顺序：先启动和权限，再用户点名的主流程，再只在新系统上才出现的行为。
6. 按输出格式写。没有发现可能变化时，也要写「按已给材料，未见需要单列的行为变化」，并列出仍建议走一遍的启动路径。

## 输出

```markdown
# 升级影响清单

升级：{targetSdk / 依赖 / Gradle}
旧值 → 新值：{逐项照抄}
材料：{读过的文件。没读仓库则写未读仓库}

## 行为可能变化

| 变化 | 来自哪项升级 | 可能看到的现象 | 项目里哪里可能碰到 | 依据 |
| --- | --- | --- | --- | --- |
| | | | | 官方说明 / 【待核对官方说明】 / 项目代码 |

## 需要回归的页面

| 顺序 | 页面或流程 | 回归什么 | 怎样算通过 |
| --- | --- | --- | --- |
| 1 | | | |

未见的功能：{没有则写无}

## 先不要做的

{与这次升级无关、容易被顺手改掉的项。没有则写无}

还缺：{前后版本、官方说明、页面名单。没有则写无}
```
