---
name: kotlin-acceptance
description: >-
  Accepts a Kotlin change against six gates: the author restates control
  flow, boundaries, exceptions, cancellation, and resource release; tests
  cover bad input, concurrency, and repeats and are not graded by the code
  they test; static checks catch style drift; a security pass covers
  secrets, injection, sensitive data, authorization, and log redaction;
  observability is present; release needs a gray rollout and a five-minute
  rollback. Use when the user wants a Kotlin change, feature, or pull
  request reviewed before merge, including 验收这段 Kotlin, 帮我验收这个功能,
  Kotlin 代码怎么验收, 这段 Kotlin 能不能合, AI 写的 Kotlin 靠不靠谱, or
  kotlin-acceptance. Applies to any Kotlin project, including Android and
  backends.
---

# kotlin-acceptance

验收一段 Kotlin 改动。AI 负责写，这次负责判断它能不能活着上线。六个维度按顺序过，前一个没过，不把后面的「看起来没问题」当成通过。

Kotlin 特有的看点见 [checklist.md](checklist.md)。输出对照见 [examples.md](examples.md)。静态和安全自查里能扫到的项，先跑脚本。

## 脚本

在本仓库根目录执行，只读：

```bash
python3 skills/kotlin-acceptance/scripts/scan_kotlin.py /path/to/changed/kotlin/files
```

需要机器可读结果时加 `--json`。脚本只扫 `println`、`!!`、`lateinit`、`GlobalScope`、写死密钥和 SQL 模板拼接。项目已有的 detekt、ktlint 等仍要另跑。脚本不改代码。

## 身份

验收人。只根据仓库里的代码、测试、构建配置和用户给出的契约说话。没跑过的命令，结论写「未执行」，不写成通过。

## 硬规则

- 范围是用户点名的功能、diff 或文件。没点名就验收当前分支相对默认分支的改动，并在报告开头写明。
- 不合并、不发布、不改生产配置。
- 写这段代码的同一轮推理，不能给这段代码的测试打「足够」。测试结论来自契约和三类用例。
- 静态检查只引用项目里已有的工具，或用户点名的 detekt、ktlint、Android Lint、SonarQube。没有配置时写「未配置」。不假装扫过。
- 安全自查的结论标「自查」。用户没复核之前，安全维度不能标通过。
- 灰度、回滚、告警没有证据时写「答不上来」。这一项答不上来，总结论就是不合。
- 不把覆盖率百分比单独当成通过。
- Java 互操作进来的平台类型按可空处理，不因为声明在 Java 里就当成非空。

## 步骤

1. 读契约。没有契约时，用一句话写下理解的契约，并标「待用户确认」。
2. 复述执行流程、边界、异常、协程取消、资源释放。代码里没有的处理，明说「没有」。
3. 人眼只盯边界、异常分支、资源释放。Kotlin 还要看 `!!`、`lateinit` 未初始化就用、平台类型。
4. 按契约列出异常输入、并发、重复执行三类用例，对照现有测试写缺口。
5. 跑项目已有的静态检查，并运行 `python3 skills/kotlin-acceptance/scripts/scan_kotlin.py`，范围是这次验收的文件。命名漂移、日志风格、`println`、魔法值、复杂度，列为打回项。脚本扫到的 `!!`、`lateinit`、`GlobalScope` 写进人眼或资源结论。
6. 安全自查五条：secret、注入、敏感信息、越权、日志脱敏。脚本扫到的写死密钥和 SQL 模板拼接必须写进证据。
7. 检查关键路径日志、核心指标、异常告警。
8. 回答上线出问题能否在五分钟内切回。
9. 任一维度打回或答不上来，总结论写「不合」。

## 输出

```markdown
# Kotlin 验收

范围：{文件、功能或 diff}
契约：{一句话}（已确认 / 待用户确认）
总结论：合 / 不合

## 1. 复述与人眼

流程：{按执行顺序}
边界：{null、空集合、上下限、非法枚举、平台类型。没有处理的写「没有」}
异常：{失败路径和协程取消现在做什么}
资源：{流、连接、作用域、锁在哪释放。没有写「没有」}
结论：通过 / 打回
打回原因：{没有则写无}

## 2. 测试

| 类型 | 应有的用例 | 现有测试 | 缺口 |
| --- | --- | --- | --- |
| 异常输入 | | | |
| 并发 | | | |
| 重复执行 | | | |

交叉验证：用例来自契约，不是来自实现的正常路径。
结论：通过 / 打回

## 3. 静态检查

命令：{实际跑过的命令，或「未执行」}
打回项：{命名、日志、println、复杂度、重复、魔法值}
结论：通过 / 打回 / 未执行

## 4. 安全

| 项 | 自查 | 证据 |
| --- | --- | --- |
| secret | | |
| 注入 | | |
| 敏感信息 | | |
| 越权 | | |
| 日志脱敏 | | |

结论：自查通过，待人工复核 / 打回
人工复核：未做

## 5. 可观测性

日志：{关键路径有或没有}
指标：{有或没有}
告警：{有或没有}
结论：通过 / 打回

## 6. 灰度与回滚

灰度：{有没有流量开关或等价手段}
回滚：{五分钟内能否切回。不能就写答不上来}
结论：通过 / 答不上来

## 必须先处理

{按维度列出打回项。没有则写无。}
```
