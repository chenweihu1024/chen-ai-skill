---
name: function-check
description: >-
  Reviews uncommitted workspace changes at function granularity only.
  For each changed function, checks whether inputs and outputs match the
  expected contract, which boundary cases are unhandled, and whether a
  runtime exception could stop the program. Read-only: reports risks and
  does not edit code. Use when the user asks to check uncommitted or local
  function changes for wrong inputs, outputs, boundary cases, or runtime
  exceptions, including 检查未提交的改动, 看看这些函数有没有问题, 方法有没有边界问题,
  会不会空指针, 帮我看下刚改的函数, or function-check.
---

# function-check

对当前工作区里还没提交的改动，只做函数维度的检查。像方法级单测那样看输入、输出、边界和会不会在运行时抛错中断。不改文件，不提交，不跑会改状态的命令。

语言看点见 [languages.md](languages.md)。未提交改动和碰到的函数先用脚本列出。

## 脚本

在本仓库根目录执行，只读：

```bash
python3 skills/function-check/scripts/list_changed_functions.py --repo /path/to/repo
```

需要机器可读结果时加 `--json`。脚本只读 `git diff HEAD` 和未跟踪文件，不改代码。

## 硬规则

- 只看未提交改动：已暂存和未暂存都算，用 `git diff HEAD` 和未跟踪文件。已提交的代码不查。
- 只检查函数、方法、闭包。配置、文档、样式、纯数据文件跳过，并在报告里列出跳过了什么。
- 不修改任何文件，不格式化，不补测试，不提交。
- 不评价这次改动以外的旧逻辑。旧函数只有在被这次改动调用、且新调用会改变它的输入时，才作为调用方写进提醒。
- 预期来自函数名、注释、类型、调用方和同文件里已有的测试。找不到预期时写「预期不明」，不要自己发明业务规则。
- 没实际运行的路径，结论写「静态判断」。不把猜测写成已经复现。

## 步骤

1. 确认当前目录是 git 仓库。不是就停。
2. 运行 `python3 skills/function-check/scripts/list_changed_functions.py`。没有改动就写「没有未提交改动」，结束。
3. 以脚本列出的文件和函数为范围。重命名算改动。只改了注释、函数体没变的，仍看一眼注释是否改变了对外承诺。脚本没识别出函数名的文件，再打开 diff 补看，并在报告里写明。
4. 对每个函数写四件事：
   - 输入：参数、默认值、可空、调用方实际传入的值。
   - 输出：返回值、抛错、回调、修改了哪些外部状态。
   - 边界：空、零、负数、空集合、越界、重复调用、并发下的共享状态。只列这个函数真的可能碰到的。
   - 运行时中断：空引用、越界、除零、解析失败、未处理的异常、资源未关闭后继续使用。
5. 每个问题写清：文件、函数、哪一种输入会出问题、可能的结果。没有问题的函数写「未见上述问题」。
6. 按输出格式提醒用户。最后一句写明：以上只是提醒，代码没有改动。

## 输出

```markdown
# 函数检查

范围：未提交改动
语言：{实际看到的语言}
跳过：{非函数改动，没有则写无}

## {文件} · {函数名}

预期：{输入和输出应该是什么。不明则写预期不明}
输入：{看到的参数和调用}
输出：{返回、抛错、副作用}
边界：{未处理的边界，没有则写未见}
运行时：{可能导致中断的路径，没有则写未见}
提醒：{一句。没有问题则写未见需要提醒的问题}

## 汇总

{有问题的函数列表。全部没有则写：未提交的函数里，没有看到输入输出、边界或运行时中断方面的问题。}

以上只是提醒，代码没有改动。
```
