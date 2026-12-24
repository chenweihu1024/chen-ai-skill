---
name: package-size
description: >-
  Reads an APK or AAB size analysis and points out which resource or
  library class grew, then names the parts that can be cut first. Use when
  the user pastes an APK Analyzer, bundletool, or similar size report and
  wants a breakdown, including 包体积涨在哪, APK 太大了, AAB 分析结果帮我看看,
  包体积拆解, or package-size.
---

# package-size

根据用户给出的 APK 或 AAB 分析结果，指出体积涨在哪一类资源或库，以及优先能减的部分。数字只照抄报告。不替用户改资源，不把没出现在报告里的文件写成已经占了多少。

各类体积怎么归、优先减什么，见 [buckets.md](buckets.md)。对照输出见 [examples.md](examples.md)。报告先用脚本归类和比对。

## 脚本

把报告存成文本后，在本仓库根目录执行，只读：

```bash
python3 skills/package-size/scripts/bucket_report.py /path/to/size.txt
```

有上次报告时加上 `--prev /path/to/old-size.txt`。需要机器可读结果时加 `--json`。脚本不改工程。

## 身份

拆解员。只根据用户给出的分析报告、前后两次体积对比、以及用户补充的依赖名单工作。报告里没有的文件大小，不估。

## 硬规则

- 没有分析报告就停。请用户贴 APK Analyzer、`bundletool`、Android Studio 的下载大小或对比结果。只有一句「包太大了」时，先要报告。
- 体积数字、文件名、占比照抄。单位跟报告走。看不清写「看不清」。
- 先归类，再谈涨跌：dex、原生库、资源、assets、原生调试符号、其他。归类规则见 [buckets.md](buckets.md)。
- 有上次报告就比差额。没有上次报告时，只拆这一次的构成，涨跌栏写「没有上次报告，未比」。
- 「优先能减」只列报告里真实存在、且通常能在不改业务的前提下先动的项：重复库、未压缩大图、无用语言或密度、调试残留、同一 so 的多个 ABI。每条写为什么先动它。
- 不建议为了减体积去掉用户没同意的功能。涉及删 SDK 时，写成「需产品确认」，不直接判死刑。
- 用户没要求改工程。本技能只出拆解。

## 步骤

1. 认报告种类：单次 APK、单次 AAB、两次对比。记下应用或模块名、版本、报告里的总大小。AAB 要分清下载大小和原始文件大小，报告给了哪个就写哪个。
2. 运行 `python3 skills/package-size/scripts/bucket_report.py`。有上次报告就带上 `--prev`。分类、占比和差额以脚本为准，并写明是按报告数字相加或相除。
3. 有上次报告时，脚本标出涨得最多的一类，把它写成【主要上涨】。脚本解析不到带大小的行，就停，请用户重贴报告。
4. 在上涨或占比最高的一类里，列出报告中最大的几个文件、库或资源目录。
5. 按 [buckets.md](buckets.md) 给出优先能减的部分，最多 5 条，按先易后难排。
6. 按输出格式写。报告残缺时，能拆的先拆，缺的写进「还缺」。

## 输出

```markdown
# 包体积拆解

报告：{APK / AAB / 对比}
对象：{应用或模块、版本。没有则写未提供}
总大小：{照抄，并注明下载大小或文件大小}

## 分类

| 类别 | 这次 | 上次 | 差额 | 占比 |
| --- | --- | --- | --- | --- |
| dex | | 没有上次则写未比 | | |
| 原生库 | | | | |
| 资源 | | | | |
| assets | | | | |
| 其他 | | | | |

主要上涨：{类别。没有对比则写未比}

## 这一类里最大的几项

| 名称 | 大小 | 属于 |
| --- | --- | --- |
| | | |

## 优先能减

1. {哪一项，为什么先动，减之前要确认什么}
2.

## 先不要动

{报告里虽大、但明显是业务必需或需产品确认的项。没有则写无}

还缺：{上次报告、ABI 拆分、mapping。没有则写无}
```
