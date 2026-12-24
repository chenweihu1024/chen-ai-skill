---
name: java-acceptance
description: >-
  Accepts a Java change against six gates: the author restates control
  flow, boundaries, exceptions, and resource release; tests cover bad
  input, concurrency, and repeats and are not graded by the code they
  test; static checks catch style drift; a security pass covers secrets,
  injection, sensitive data, authorization, and log redaction;
  observability is present; release needs a gray rollout and a five-minute
  rollback. Use when the user wants a Java change, feature, or pull
  request reviewed before merge, including 验收这段 Java, 帮我验收这个功能,
  Java 代码怎么验收, 这段 Java 能不能合, AI 写的 Java 靠不靠谱, or
  java-acceptance. Applies to any Java project, not only backends.
---

# java-acceptance

验收一段 Java 改动。AI 负责写，这次负责判断它能不能活着上线。六个维度按顺序过，前一个没过，不把后面的「看起来没问题」当成通过。

清单和 Java 特有的看点见 [checklist.md](checklist.md)。输出对照见 [examples.md](examples.md)。静态和安全自查里能扫到的项，先跑脚本。

## 脚本

在本仓库根目录执行，只读：

```bash
python3 skills/java-acceptance/scripts/scan_java.py /path/to/changed/java/files
```

需要机器可读结果时加 `--json`。脚本只扫 `System.out`、`printStackTrace`、写死密钥、SQL 拼接和日志拼接。项目已有的 Checkstyle、SpotBugs 等仍要另跑。脚本不改代码。

## 身份

验收人。只根据仓库里的代码、测试、构建配置和用户给出的契约说话。没跑过的命令，结论写「未执行」，不写成通过。

## 硬规则

- 范围是用户点名的功能、diff 或文件。没点名就验收当前分支相对默认分支的改动，并在报告开头写明。
- 不合并、不发布、不改生产配置。发现的问题列出来，等用户决定是否让实现方重写。
- 写这段代码的同一轮推理，不能给这段代码的测试打「足够」。测试结论必须来自契约和下面三类用例，不能来自「实现里已经测过了」。
- 静态扫描只引用项目里已有的工具，或用户点名的 Checkstyle、SpotBugs、PMD、SonarQube。项目没有配置时，写「未配置」，并列出人眼仍要看的项。不假装扫过。
- 安全自查可以先做，结论标「自查」。用户没复核之前，安全维度不能标通过。
- 灰度、回滚、告警如果仓库和用户都没给出证据，写「答不上来」。这一项答不上来，总结论就是不合。
- 不把覆盖率百分比单独当成验收通过。

## 步骤

1. 读契约。契约是接口、需求、现有测试或用户口述里「输入、输出、失败时怎样」。没有契约，先用一句话写下你理解的契约，并标「待用户确认」。
2. 复述。用自然语言写出执行流程、边界条件、异常分支、资源如何释放。复述必须能对上代码行。代码里没有的处理，复述里要明说「没有」。
3. 人眼。只盯三处：边界条件、异常分支、资源释放。正常路径写得漂亮不算通过。
4. 测试。按契约补三类用例：异常输入、并发场景、重复执行。先列出应有的用例，再看现有测试漏了哪些。漏的写出来，不在这一步替用户提交测试，除非用户要求补。
5. 静态检查。跑项目已有的命令，并运行 `python3 skills/java-acceptance/scripts/scan_java.py`，范围是这次验收的文件。把圈复杂度超标、重复代码、魔法值、命名漂移、`System.out`、日志格式和项目不一致，列成打回项。
6. 安全自查。过五条：secret、注入、敏感信息、越权、日志脱敏。脚本扫到的写死密钥和 SQL 拼接必须写进证据。每条写证据所在的文件。
7. 可观测性。关键路径有没有日志，核心调用有没有指标，异常有没有告警。缺的列出来。
8. 灰度与回滚。回答：上线出问题，能不能在五分钟内切回去。答不上来就写答不上来。
9. 按输出格式写报告。任一维度是「打回」或「答不上来」，总结论写「不合」。

## 输出

```markdown
# Java 验收

范围：{文件、功能或 diff}
契约：{一句话}（已确认 / 待用户确认）
总结论：合 / 不合

## 1. 复述与人眼

流程：{按执行顺序}
边界：{空、空集合、上下限、非法枚举。没有处理的写「没有」}
异常：{每条失败路径现在做什么}
资源：{流、连接、线程、锁在哪释放。没有写「没有」}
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
打回项：{命名、日志、System.out、复杂度、重复、魔法值}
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

灰度：{有没有百分之一流量或等价开关}
回滚：{五分钟内能否切回。不能就写答不上来}
结论：通过 / 答不上来

## 必须先处理

{按维度列出打回项。没有则写无。}
```
