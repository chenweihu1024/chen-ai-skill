# 危险权限和容易漏写的说明

只根据用户材料勾选。下表用来认名称，不用来给应用补一套「常见权限」。

## 危险权限

清单或合并结果里出现下面这些，就列入危险权限栏：

- 位置：`ACCESS_FINE_LOCATION`、`ACCESS_COARSE_LOCATION`、`ACCESS_BACKGROUND_LOCATION`
- 相机和麦克风：`CAMERA`、`RECORD_AUDIO`
- 通讯录和日历：`READ_CONTACTS`、`WRITE_CONTACTS`、`GET_ACCOUNTS`、`READ_CALENDAR`、`WRITE_CALENDAR`
- 电话和通话记录：`READ_PHONE_STATE`、`READ_PHONE_NUMBERS`、`CALL_PHONE`、`ANSWER_PHONE_CALLS`、`READ_CALL_LOG`、`WRITE_CALL_LOG`、`ADD_VOICEMAIL`、`USE_SIP`、`PROCESS_OUTGOING_CALLS`、`ACCEPT_HANDOVER`
- 短信：`SEND_SMS`、`RECEIVE_SMS`、`READ_SMS`、`RECEIVE_WAP_PUSH`、`RECEIVE_MMS`
- 身体传感器：`BODY_SENSORS`、`BODY_SENSORS_BACKGROUND`
- 活动识别：`ACTIVITY_RECOGNITION`
- 存储和媒体：`READ_EXTERNAL_STORAGE`、`WRITE_EXTERNAL_STORAGE`、`ACCESS_MEDIA_LOCATION`、`READ_MEDIA_IMAGES`、`READ_MEDIA_VIDEO`、`READ_MEDIA_AUDIO`、`READ_MEDIA_VISUAL_USER_SELECTED`
- 附近设备：`BLUETOOTH_SCAN`、`BLUETOOTH_CONNECT`、`BLUETOOTH_ADVERTISE`、`NEARBY_WIFI_DEVICES`、`UWB_RANGING`
- 通知：`POST_NOTIFICATIONS`

`ACCESS_BACKGROUND_LOCATION` 必须和前台定位分开写。只声明了后台定位、材料里看不到后台使用场景时，商店说明栏标漏写或【待写】。

## 使用时机怎么写

写成用户能听懂的一句，并带上代码位置：

- 进入某个页面时申请
- 用户点了某个按钮之后才申请
- 启动时申请
- 后台服务或推送到达时使用

代码是先申请、很久以后才调用，两处都写。只看到 `checkSelfPermission`、看不到真正调用，时机写「看到了检查，没看到调用」。

第三方 SDK 的权限：合并清单里有、业务代码没有，依据写「合并清单或依赖」，时机写「业务代码未见，需向该 SDK 的说明核对」。SDK 名字材料里没有，就写依赖名不明。

## 商店说明容易漏写的项

用户给了隐私政策或权限说明草稿时，逐项对。没给草稿时，这些项全部标【待写】：

- 每项危险权限的使用目的，且目的和代码里的功能对得上
- 是否在后台使用位置、麦克风或身体传感器
- 收集哪些个人信息：账号、手机号、位置、设备标识、相册、通讯录。只写材料里看得到的
- 第三方 SDK 及其收集的信息。Manifest 或 Gradle 里能看到 SDK，说明里没出现，标漏写
- 信息是否共享、转让、公开披露
- 存储地点和保存期限。材料没写就标漏写或【待写】，不替用户填一个期限
- 用户如何查阅、更正、删除，以及如何注销账号
- 权限拒绝后，哪些功能不可用
- 面向儿童或需要监护人同意时，材料里有没有对应说明。应用是否面向儿童，用户没说就写「未说明是否面向儿童」

`queries`、精确闹钟、前台服务类型、全屏通知，不一定是危险权限，但商店或系统常要单独解释。清单里出现了，就在「上架前还要核对」里点名。

## 不要写进结论的

- 不根据应用名称猜测它一定用了定位或通讯录。
- 不把「可能有统计 SDK」写成已经集成。
- 不替用户撰写可直接提交的完整隐私政策。只列出漏项和建议补上的一句。
