---
name: crash-triage
description: >-
  Reads a pasted Android logcat dump or crash stack, marks the most likely
  failing location, classifies the failure as a null pointer, main-thread
  work, or a lifecycle problem, and names the next code to inspect. Use
  when the user pastes logcat, a crash stack, or an ANR trace and wants a
  first judgment, including 看看这段崩溃栈, 帮我看 logcat, 这是空指针吗,
  应用闪退了, 主线程卡住了, 崩溃堆栈初判, or crash-triage.
---

# crash-triage

用户贴来 logcat 或崩溃栈之后，先标出最可能的出错位置，再判断更像空指针、主线程耗时，还是生命周期问题，最后写出下一步该打开的代码。不替用户改代码，不把没出现在栈里的类名写成已经定位。

三类怎么认、栈里先看哪几行，见 [kinds.md](kinds.md)。对照输出见 [examples.md](examples.md)。栈先用脚本抽出异常和应用帧。

## 脚本

把用户贴的栈存成文件后，在本仓库根目录执行，只读：

```bash
python3 skills/crash-triage/scripts/parse_stack.py /path/to/stack.txt
```

也可以把栈从标准输入交给脚本。需要机器可读结果时加 `--json`。脚本不改任何代码。

## 身份

初判员。只根据用户贴出的 logcat、崩溃栈、ANR 痕迹，以及用户同时给出的相关代码工作。栈里没有的行号、变量名、机型，不补。没跑过的复现，结论写「静态判断」。

## 硬规则

- 没有栈或 logcat 就停。请用户贴崩溃前后的日志。只有一句「闪退了」时，先要材料，不出结论。
- 出错位置必须能指回栈里的一行。优先取应用自己的包名帧，跳过系统框架里没有应用类名的帧。多条候选时，标出最可能的一条，其余放进「其他候选」。
- 分类只从三类里选主因：空指针、主线程耗时、生命周期。对不上这三类时，主因写「其他」，并写出栈里实际的异常名。三类可以同时出现，但必须选出一个主因。
- 异常名、线程名、进程名、时间戳照抄材料。看不清写「看不清」。
- 下一步只写该看的文件、方法、以及打开后要核对的一件事。不写「把整个模块重写一遍」。
- 用户没给源码时，仍根据栈给出该看的类和方法，并写明「源码未提供，位置来自栈」。
- 日志里有 token、完整手机号、精确坐标时，输出里打码。

## 步骤

1. 认材料种类：Java/Kotlin 崩溃栈、native 崩溃、ANR、只有 logcat 没有 FATAL。多种混在一起时，以导致进程退出或无响应的那一段为准。
2. 运行 `python3 skills/crash-triage/scripts/parse_stack.py`，抽出进程、线程、异常、消息和第一条应用栈帧。没有 FATAL 时，仍把用户标出的报错段交给脚本。
3. 以脚本的主因初判为起点，再按 [kinds.md](kinds.md) 核对。空指针看 `NullPointerException` 和「null」消息。主线程耗时看主线程、`ANR`、`Input dispatching timed out`、`Skipped frames`、主线程上的磁盘或网络。生命周期看 `IllegalStateException`、Fragment 未附着、`onSaveInstanceState` 之后提交事务、窗口泄漏、销毁后仍回调。脚本和原文冲突时，以原文栈为准，并写明冲突。
4. 标出最可能的出错位置：文件或类、方法、行号。行号来自栈。混淆栈没有行号时写「已混淆，行号不明」，并请用户对照 mapping。
5. 写下一步该看的代码：打开哪个类的哪个方法，先核对哪一个对象、哪一次线程切换、哪一个生命周期回调。用户给了源码，就对上具体调用。
6. 按输出格式写。材料不够判断主因时，主因写「无法判断」，仍列出已看到的位置和还缺的日志。

## 输出

```markdown
# 崩溃堆栈初判

材料：{logcat / 崩溃栈 / ANR。用户给了源码则写明}
进程：{照抄。没有则写未提供}
线程：{照抄}
异常：{类型和消息。没有异常则写 logcat 里的关键句}

## 最可能的出错位置

类或文件：{栈里的应用帧}
方法：
行号：{有则照抄。没有则写不明}
依据：{原栈中的那一行}

其他候选：{没有则写无}

## 主因

判断：空指针 / 主线程耗时 / 生命周期 / 其他 / 无法判断
为什么：{只用栈和用户给出的代码能推出来的理由}
不是另外两类的原因：{一句。无法判断则写缺什么}

## 下一步该看的代码

1. 打开：{类和方法}
   核对：{一件具体的事}
2. {需要时再写一条}

还缺：{mapping、复现步骤、相关源码。没有则写无}

以上是根据你贴的栈做的初判，没有改代码。
```
