# 例子

虚构栈，只用来对照怎么写。类名和行号必须来自用户当次贴出的材料。

## 空指针

用户贴：

```
FATAL EXCEPTION: main
Process: com.example.app, PID: 1234
java.lang.NullPointerException: Attempt to invoke virtual method 'java.lang.String com.example.app.User.getName()' on a null object reference
    at com.example.app.ProfileActivity.bind(ProfileActivity.kt:42)
    at com.example.app.ProfileActivity.onCreate(ProfileActivity.kt:28)
```

合格写法：

- 位置：`ProfileActivity.bind`，行号 42。
- 主因：空指针。消息写明 `User` 是 null。
- 下一步：打开 `ProfileActivity.bind`，核对该 `User` 从哪来，哪条路径没赋值就调用了 `getName()`。
- 不写：一定是接口没返回。接口是否失败，栈里没有。

## 生命周期

用户贴：`IllegalStateException: Can not perform this action after onSaveInstanceState`，应用帧在 `HomeActivity.showResult`。

合格写法：

- 主因：生命周期。
- 下一步：打开提交 Fragment 事务的位置，核对该调用是否可能发生在 `onSaveInstanceState` 之后，例如异步回调回来时页面已经进后台。

## 不合格

- 栈里没有行号，却写成「第 42 行」。
- 只有 `Skipped 40 frames`，没有主线程栈，却断定是某一个具体方法在读数据库。
- 把系统帧 `ActivityThread.main` 标成业务出错位置。
