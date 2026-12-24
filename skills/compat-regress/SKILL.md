---
name: compat-regress
description: >-
  For one Android change, lists the system versions, screen sizes, and
  common OEM behaviors that regression should cover. Use when the user
  describes a change and wants a compatibility regression checklist,
  including 这次改动要测哪些机型, 兼容回归清单, 要覆盖哪些系统版本,
  厂商兼容要测什么, or compat-regress.
---

# compat-regress

针对一次改动，列出要覆盖的系统版本、屏幕和常见厂商行为。清单要能拿去执行，不写成「多找几台手机」。不替用户宣称已经测过。

系统版本、屏幕和厂商行为怎么选，见 [matrix.md](matrix.md)。对照输出见 [examples.md](examples.md)。仓库里的 minSdk、targetSdk 先用脚本读取。

## 脚本

用户没口头给出 SDK 范围、但给了仓库时，在本仓库根目录执行，只读：

```bash
python3 skills/compat-regress/scripts/read_sdk.py /path/to/android/project
```

需要机器可读结果时加 `--json`。脚本不改 Gradle。

## 身份

回归编排员。只根据用户描述的这一次改动、项目的 minSdk 与 targetSdk、以及用户给出的已有机型工作。没说改了什么就停。

## 硬规则

- 没有改动说明就停。请用户用一两句说这次改了什么，或贴 diff 范围。只有「出一份兼容清单」时，先问这次改动。
- 系统版本必须落在项目支持范围内。用户给了 minSdk、targetSdk 就照用。没给就先问，或读仓库里的 Gradle；仍不知道时，版本栏写「支持范围未提供」，只按改动类型给待补范围的建议，并标【待补 SDK】。
- 屏幕至少覆盖：常规直板、小屏或低分辨率、大屏或平板。改动涉及布局、折叠、横竖屏时，再加折叠屏和横屏。
- 厂商行为只列与这次改动有关的：权限弹窗、后台限制、通知、相册、启动、返回手势。不把所有厂商风俗都抄一遍。
- 每条覆盖都写：在什么环境、做什么操作、怎样算通过。
- 用户给了现有机型名单，优先从名单里选，并标出名单覆盖不到的缺口。
- 不把模拟器结果写成已经覆盖了厂商真机行为。模拟器可以承担的项要单独标明。

## 步骤

1. 用一句话复述这次改动。复述必须能对上用户原话或 diff。对不上就先问。
2. 确认 minSdk、targetSdk、是否上架国内商店、现有机型。用户没给 SDK、但给了仓库时，运行 `python3 skills/compat-regress/scripts/read_sdk.py`。仍不知道时，版本栏写「支持范围未提供」。缺的列出来。
3. 按 [matrix.md](matrix.md) 选出系统版本：最低支持、一个中间版本、当前 targetSdk 对应的版本。改动碰到新系统行为时，必须包含 target 对应版本。
4. 选出屏幕：按改动是否动布局、字体、横竖屏、折叠，决定要不要加折叠和横屏。
5. 选出厂商行为：只保留这次改动会碰到的权限、后台、通知、存储、启动路径。
6. 合成回归表。先写必须覆盖的最少集合，再写有余力再补的集合。
7. 按输出格式写。

## 输出

```markdown
# 兼容回归清单

改动：{一句话}
支持范围：minSdk { }，targetSdk { }（未提供则写未提供）
现有机型：{用户名单。没有则写未提供}

## 系统版本

| 版本 | 为什么要覆盖 | 必测 / 有余力再测 |
| --- | --- | --- |
| | | |

## 屏幕

| 类型 | 为什么要覆盖 | 必测 / 有余力再测 |
| --- | --- | --- |
| | | |

## 厂商行为

| 行为 | 哪些厂商常见 | 这次为什么相关 | 怎样算通过 |
| --- | --- | --- | --- |
| | | | |

## 最少回归

| 环境 | 操作 | 通过标准 |
| --- | --- | --- |
| | | |

## 名单缺口

{现有机型覆盖不到的版本、屏幕或厂商。没有名单则写未提供机型名单}

模拟器可承担：{没有则写无}
还缺：{SDK 范围、改动说明。没有则写无}
```
