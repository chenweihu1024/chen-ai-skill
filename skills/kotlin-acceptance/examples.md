# 例子

虚构改动，只用来对照结论。

## 打回

改动：`suspend fun cancel(id: String)` 里 `repository.find(id)!!.status = CANCELLED`。`find` 的返回类型是可空。测试只覆盖了订单存在。协程里 `catch (e: Exception)` 包住了整段逻辑。没有功能开关。

合格写法：

- 复述写明：`find` 返回 null 时 `!!` 会抛错，没有业务分支。
- `catch (e: Exception)` 会吃掉取消，异常分支打回。
- 测试缺口：异常输入缺「订单不存在」。
- 回滚：答不上来。
- 总结论：不合。

## 不合格

- 因为编译通过、单测全绿，总结论写成合。
- 把 Java 返回的平台类型当成非空，复述里不提。
- 没跑 detekt，却写静态检查通过。
- 安全自查后直接写成通过，不留人工复核。
