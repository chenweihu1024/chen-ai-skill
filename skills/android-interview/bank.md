# Android 题库

选题时优先检索：

- https://www.nowcoder.com/discuss/597943530740359168
- https://juejin.cn/post/7698200712346468362
- https://mj.mianlingai.com/interview/bytedance-doubao-client-first-round-2915584/

## 校招

- Activity 的生命周期。`onPause` 和 `onStop` 的区别。
- A 启动 B 再返回，回调顺序是什么。
- Activity 的四种启动模式各适合什么。
- Handler、Looper、MessageQueue、Message 的关系。
- 为什么主线程的 `Looper.loop()` 一直循环却不会因此 ANR。
- Handler 为什么会造成内存泄漏，怎么改。
- 进程和线程的区别。Android 里为什么不能在子线程直接改界面。
- `Serializable` 和 `Parcelable` 的差别。
- 常见的内存泄漏有哪些。
- ANR 是什么，哪些操作不该放在主线程。

## 社招 3 年

- 从点击图标到 Activity 显示，经过哪些步骤。
- 启动慢时，你会先查 Application 初始化还是首帧。
- 卡顿怎么定位。掉帧和 ANR 有什么不同。
- 内存泄漏怎么用工具找到引用链。
- `View` 的 measure、layout、draw 各做什么。
- RecyclerView 为什么能复用，复用出错时常见现象是什么。
- 网络请求如何取消，页面销毁后回调怎么避免。
- Kotlin 协程取消后，界面回调还在会怎样。
- 线上崩溃怎么收集，你根据什么判断是自己的问题。

## 社招 5 年

- 启动优化做过哪些，如何确认优化没有回退。
- 包体积、内存和启动速度冲突时怎么取舍。
- 组件化之后，模块之间怎么通信，出问题怎么查。
- 一次线上 ANR 或崩溃率上升，你的排查顺序。
- 多进程时，哪些数据不能只放在内存单例里。
- 发布出问题，如何尽快回到上一版或关掉新功能。

## AI

用户确认有 AI 经验时，从这里抽 1 到 2 道。

- 客户端里调用模型时，流式结果怎么更新界面，页面销毁后怎么停。
- 端侧模型和云端模型怎么选，依据是延迟、隐私还是效果。
- 你用 AI 写 Android 代码时，生命周期和线程相关的代码为什么要自己再看。
- 3 年和 5 年：模型请求的超时、重试和弱网，客户端怎么处理才不卡主线程。

## 算法

题单：https://leetcode.cn/studyplan/top-100-liked/

校招：两数之和、有效的括号、反转链表、二叉树的最大深度。

3 年和 5 年：无重复字符的最长子串、三数之和、LRU 缓存、二叉树的层序遍历、岛屿数量。
