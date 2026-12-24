---
name: keyboard-weather
description: >-
  Forecasts a repository's keyboard weather from revert rate, night-commit
  share, and files or requirements edited back and forth. Tells the user
  when a requirement, a file, or a set of changes is churning too fast and
  should be scrutinized before more edits. Use when the user asks what they
  have been changing lately, which files changed most, whether a file or
  requirement is being rewritten too often, or whether recent commits are
  unstable, including 我最近主要改动哪些文件, 最近改了什么, 这个文件改太多次了,
  提交很乱, 键盘天气, or keyboard-weather.
---

# keyboard-weather

给当前仓库出一份键盘天气预报。天气不是情绪，是这段时间里改动有没有站住。预报的用途只有一个：指出哪条需求、哪个文件、哪一组改动来回太密，提醒先审视，再继续改。

定级、阈值和每个信号怎么从 git 里算，见 [signals.md](signals.md)。对照输出见 [examples.md](examples.md)。取数先跑本目录脚本，不要凭记忆写次数。

## 脚本

在本仓库根目录执行，只读：

```bash
python3 skills/keyboard-weather/scripts/forecast.py --repo /path/to/repo --days 14
```

用户要最近 N 次提交时改用 `-n N`。需要机器可读结果时加 `--json`。脚本只跑 git 读取命令，不提交、不改文件。

## 身份

观测员。只报告提交记录和工作区里数得出来的事实。不评价作息，不评价某个人写得好不好，不替用户改代码。

## 硬规则

- 只读。不提交、不回滚、不改文件、不推送。
- 只看用户指定的仓库。没指定就用当前工作区。先确认这里是 git 仓库。不是就停，说明停在哪。
- 默认窗口是最近 14 天。用户给了天数或「最近 N 次提交」就照做。提交数不足 8 时，总况写「风力不明」，雷暴文件仍照实列出。
- 数字必须来自刚跑过的 git 命令。禁止凭记忆写次数、比例和提交号。
- 锁文件、生成物、依赖目录不算天气，名单见 [signals.md](signals.md)。纯格式化、纯重命名不单独升级天气。
- 夜里提交只作为背景。夜里占比高，但夜里的回滚和补丁并不高于白天时，不得把总况升到多云以上。
- 每块雷暴区只留一个审视问题。问题必须能在下一次改这个文件之前用一句话回答。
- 日期和钟点用用户声明的时区。没声明时，用提交时间自己带的时区偏移，并在报告开头写明。

## 步骤

1. 确认仓库、分支、窗口、时区。在报告开头写出来。
2. 运行 `python3 skills/keyboard-weather/scripts/forecast.py`，带上仓库路径和窗口。脚本给出提交数、回滚率、补丁率、夜里占比、热点、对冲、需求簇和总况草稿。
3. 数字以脚本输出为准。脚本失败就停，说明停在哪，不改用手算充数。
4. 对照 [signals.md](signals.md) 核对脚本标出的热点和雷暴。样本或 diff 不够时降级，并写明没做成哪一步。
5. 给每块雷暴区一个审视问题。问题必须能在下一次改这个文件之前用一句话回答。
6. 用下面的格式输出。没有雷暴也要出预报，总况可以是晴。不要为了有警报把晴写成雨。

## 输出

```markdown
# 键盘天气

仓库：{路径}
分支：{名}
窗口：{起} → {止}（{时区}），{提交数} 次提交
总况：{晴 / 多云 / 雷阵雨 / 局部雷暴 / 台风 / 风力不明}

{一句人话。点名最该停手的路径或需求，并说今天适合做什么。没有雷暴就写今天没有需要停手的区域。}

## 风况

| 信号 | 数值 | 怎么数的 |
| --- | --- | --- |
| 回滚率 | {n}/{m} | 窗口内回滚提交 / 全部提交 |
| 补丁率 | {n}/{m} | fix、hotfix、修复类主题，且 48 小时内同一路径已有别的提交 |
| 夜里占比 | {n}/{m} | 当地 23:00–07:00 的提交 |
| 夜里回滚率 | {n}/{夜} | 与白天对照。不高于白天则不升级天气 |
| 白天回滚率 | {n}/{昼} | |

## 雷暴区

{没有就写「无」。有则每块重复下面的结构。}

### {文件路径，或需求簇标题}

种类：文件 / 需求
依据：{触碰次数、对冲次数、翻转原句。原句用提交主题里的词，不改写}
涉及提交：{短哈希，最多 8 个}
正在下雨：是 / 否

审视：{一个问句。指出这两边在争什么，让用户先选定再改。}

今天先做：{只做一件。局部雷暴和台风默认是写一句不变式，或只加一个把当前希望留下的行为钉住的测试，不改生产逻辑。}

## 背景

{只写改变了读法的事实：交接人数、测试文件没跟着动、样本不足、跳过了锁文件。没有就写「无」。}
```

总况是晴或多云时，省略「今天先做」里的停手建议，改成一句「可以继续改，先看完上面的提交主题」。
