# 三类怎么认

先找应用自己的栈帧，再分类。系统帧只用来说明崩在哪次系统调用，不当成业务出错位置。

## 先看哪几行

1. `FATAL EXCEPTION` 或 `AndroidRuntime` 后面的异常类型和消息。
2. 第一条包名属于当前应用的 `at` 行。这是默认出错位置。
3. `Caused by`。有因由时，因由里的第一条应用帧优先于外层包装异常。
4. 线程名。`main` 上的耗时和 ANR，不要判成普通空指针，除非栈顶就是空指针。
5. native 崩溃看 `signal`、`Abort message`、`backtrace` 里第一条带应用 so 或应用符号的帧。

混淆后只剩 `a.b.c` 时，位置照抄混淆名，并要求 mapping。不要猜回原来的类名。

## 空指针

算主因，只要满足下面任一条，且栈顶不是明显的生命周期状态错误：

- 异常是 `NullPointerException`，或 Kotlin 的 `lateinit property ... has not been initialized`
- 消息里有 `null`、`Attempt to invoke ... on a null object reference`、`Parameter specified as non-null is null`
- 栈顶应用帧是在取字段、调方法、解包 `!!`、或从 Intent / Bundle / findViewById 取值之后立刻使用

下一步该看：这一帧所在方法里，被使用的那个对象从哪赋值，哪条分支会让它仍是空。`findViewById` 之后立刻使用的，先核对该 id 是否属于当前布局。

## 主线程耗时

算主因，只要满足下面任一条：

- 出现 `ANR in`、`Input dispatching timed out`、`Broadcast of Intent` 超时、`executing service` 超时
- 主线程栈停在磁盘、数据库、网络、锁等待、`Thread.sleep`、大图解码、同步 Binder
- logcat 有连续 `Skipped ... frames` 或 `Choreographer` 掉帧，且用户描述是卡住、点不动，同时没有 FATAL

下一步该看：主线程栈里最上面的应用方法，以及它调用的同步 IO 或等待。有 CPU 使用说明时照抄，没有就不要编占用百分比。

空指针发生在主线程，但进程是立刻崩溃而不是无响应：主因仍是空指针。卡住之后才崩，且栈能对上等待：主因是主线程耗时。

## 生命周期

算主因，只要异常或消息对得上下面任一条：

- `Fragment not attached`、`Can not perform this action after onSaveInstanceState`
- `IllegalStateException` 且消息涉及 `onSaveInstanceState`、`Activity has been destroyed`、`View not attached to window`
- `WindowLeaked`、`Activity ... has leaked window`
- 回调发生在 `onDestroy`、`onDestroyView` 之后，栈里能看到监听器、Handler、协程或动画仍在跑
- `BadTokenException`、在已结束的 Activity 上 `show` Dialog

下一步该看：出问题的回调是在哪个生命周期注册的，在哪个回调里该取消却没取消。Fragment 事务出问题的，先看提交事务时 Activity 是否已经 `onSaveInstanceState`。

## 其他

`OutOfMemoryError`、权限拒绝、`NetworkOnMainThreadException`、资源找不到，主因写「其他」，并照抄异常名。`NetworkOnMainThreadException` 同时说明主线程做了网络，下一步仍指向那次调用，但分类不要改写成「主线程耗时」，除非材料里还有 ANR。

## 无法判断

栈被截断、只有一行 `Fatal signal` 没有 backtrace、用户只贴了无关的 `D/` 日志：主因写无法判断，列出还缺哪一段。不要用「常见就是空指针」补上。
