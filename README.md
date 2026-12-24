# chen-ai-skill

这是一些可能用到的技能仓库。一个技能一个目录：`skills/<name>/SKILL.md`。

在AI时代潮流下编码能力不再是硬核瓶颈，能够利用AI赋能，解决实际的业务/生活问题，才是AI时代下要不断思考的命题。

## 技术类

| 技能 | 做什么 |
| --- | --- |
| [keyboard-weather](skills/keyboard-weather/SKILL.md) | 用回滚、夜里提交和反复改动给仓库出一份键盘天气预报，指出哪条需求、哪个文件、哪组改动太密，需要先审视再动手。 |
| [java-acceptance](skills/java-acceptance/SKILL.md) | 按复述与人眼、三类测试、静态检查、安全、可观测性、灰度回滚，验收任意 Java 改动。 |
| [kotlin-acceptance](skills/kotlin-acceptance/SKILL.md) | 同样六个维度验收 Kotlin 改动，并额外看空安全、平台类型和协程取消。 |
| [function-check](skills/function-check/SKILL.md) | 只检查未提交改动里的函数：输入输出是否符合预期，有没有边界问题和会中断运行的异常。只提醒，不改代码。 |
| [crash-triage](skills/crash-triage/SKILL.md) | 用户贴来 logcat 或崩溃栈后，标出最可能的出错位置，判断是空指针、主线程耗时还是生命周期问题，并写出下一步该看的代码。 |
| [permission-privacy](skills/permission-privacy/SKILL.md) | 根据 Manifest 和相关代码，列出危险权限、实际使用时机，以及应用商店说明里容易漏写的项。 |
| [upgrade-impact](skills/upgrade-impact/SKILL.md) | 升 targetSdk、换依赖或改 Gradle 之后，列出行为可能变化的点和需要回归的页面。 |
| [package-size](skills/package-size/SKILL.md) | 根据 APK 或 AAB 的分析结果，指出体积涨在哪一类资源或库，以及优先能减的部分。 |
| [compat-regress](skills/compat-regress/SKILL.md) | 针对一次改动，列出要覆盖的系统版本、屏幕和常见厂商行为。 |
| [火眼金睛](skills/sharp-eye/SKILL.md) | 凝练一篇技术文章，极致压缩，快速揪出核心问题和核心观点，不揪着发散的技术细节不放。 |
| [项目大师](skills/project-master/SKILL.md) | 输入 `project-master` 或「项目大师」即可启用。先选全量项目读取、核心逻辑分析或语法检查。需要路径时逐级列出目录，直到用户选「开始」。全量读取会说明每个文件夹和文件的作用；核心逻辑分析会讲文件逻辑和关联，并允许追问；语法检查按文件类型做 lint 或核心语法检查。仍会判断项目是 Android、iOS 还是其他类型，并给出主要语言分布。脚本只读。 |
| [AI战地记者](skills/ai-war-correspondent/SKILL.md) | 输入 `AI战地记者` 或 `ai-war-correspondent` 即可启用。先选今天、昨天、近3天、近一周或近一个月，再把该窗口里的 AI 新闻和发现排成时间线。核心看 GPT、Claude、Google 等主流大模型厂商的产品。每则已确认新闻附原文链接。没有可靠来源的内容不写成已确认新闻。 |

## 生活类

| 技能 | 做什么 |
| --- | --- |
| [keep-real](skills/keep-real/SKILL.md) | 把一篇文章里的大观点按权威材料重新看一遍。情绪句单独标出。每个大观点标明合理或不合理，并写上原因和出处。 |
| [bill-check](skills/bill-check/SKILL.md) | 核对外卖、水电、信用卡、医院收费等明细。标出重复扣款、未点项目、和上次差太多的金额，并写出该找谁、要准备哪些凭证。医院收费只做信息整理，不能替代医生、收费处或医保部门的意见。 |
| [terms-skim](skills/terms-skim/SKILL.md) | 速读租房合同、会员协议、保险条款。只抽出自动续费、退订、违约金、通知期限，并给出签字前要问的问题。只做信息整理，不能替代律师、出租方、平台或保险公司的意见。 |
| [chat-todo](skills/chat-todo/SKILL.md) | 从微信或短信里抽出谁答应了什么、截止日期、还缺什么材料，整理成今天要回的几条。 |
| [return-window](skills/return-window/SKILL.md) | 按购买日期、平台、商品类型，算出还能不能退、要不要保留包装和发票、超时后还能走哪条路。只做信息整理，不能替代平台、商家或消费者协会的意见。 |
| [appliance-check](skills/appliance-check/SKILL.md) | 冰箱不制冷、洗衣机不排水等故障，只给断电后能做的安全检查，并写明什么情况必须停手找维修。不教拆机，不给危险操作。 |

## 面试类

| 技能 | 做什么 |
| --- | --- |
| [java-backend-interview](skills/java-backend-interview/SKILL.md) | Java 后端模拟面试。先选校招、3 年或 5 年，可附简历，约 10 题后可选算法，再按 60/40 打分。 |
| [ai-agent-interview](skills/ai-agent-interview/SKILL.md) | AI Agent 开发模拟面试，流程与打分相同，题目围绕 Agent、RAG 和工具调用。 |
| [frontend-interview](skills/frontend-interview/SKILL.md) | 前端模拟面试，流程与打分相同，题目围绕 JavaScript、浏览器、框架和工程化。 |
| [ai-fullstack-interview](skills/ai-fullstack-interview/SKILL.md) | AI 全栈模拟面试，约 10 题覆盖前端、后端和模型应用。 |
| [android-interview](skills/android-interview/SKILL.md) | Android 客户端模拟面试，流程与打分相同，题目围绕生命周期、Handler、性能和稳定性。 |

这些技能可以点名，也可以在说到相关事情时自动用上。例如「这篇文章靠谱吗」会用到 `keep-real`，「核对账单」会用到 `bill-check`，「看看这份租房合同」会用到 `terms-skim`，「今天要回哪几条」会用到 `chat-todo`，「还能退吗」会用到 `return-window`，「冰箱不制冷」会用到 `appliance-check`，「我最近主要改动哪些文件」会用到 `keyboard-weather`，「我想面试 Java 后端」会用到对应的面试技能，「检查未提交的改动」会用到 `function-check`，「看看这段崩溃栈」会用到 `crash-triage`，「列一下权限清单」会用到 `permission-privacy`，「升了 targetSdk 要回归什么」会用到 `upgrade-impact`，「包体积涨在哪」会用到 `package-size`，「这次改动要测哪些机型」会用到 `compat-regress`，「火眼金睛」或「这篇文章在说什么」会用到 `sharp-eye`，「项目大师」或 `project-master` 会用到 `project-master`，「AI战地记者」或 `ai-war-correspondent` 会用到 `ai-war-correspondent`。`keep-real` 要附上文章。`bill-check` 要附上明细。`terms-skim` 要附上合同或条款原文。`chat-todo` 要附上聊天或短信，并最好说明今天日期。`return-window` 要给出购买或签收日期、平台和商品类型。`appliance-check` 要说明家电和现象。`keyboard-weather` 可附上仓库路径和天数，不附则看当前仓库最近 14 天。`java-acceptance` 和 `kotlin-acceptance` 要附上要验收的功能或文件，不附则看当前分支的改动。五份面试技能开始后，先选岗位难度，再决定是否提供简历。出题前会确认有没有 AI、Agent 或 LLM 相关经验。`function-check` 只看当前工作区还没提交的函数改动，检查完只提醒，不改代码。`crash-triage` 要附上 logcat 或崩溃栈。`permission-privacy` 要附上 Manifest，最好同时附上相关代码和商店说明草稿。`upgrade-impact` 要给出 targetSdk、依赖或 Gradle 的前后版本。`package-size` 要附上 APK 或 AAB 的分析结果。`compat-regress` 要说明这一次改了什么，并最好给出 minSdk、targetSdk 和现有机型。`sharp-eye` 要附上技术文章全文或可打开的链接。`project-master` 启用后先选三种模式之一。全量项目读取不附路径则看当前目录。核心逻辑分析和语法检查随后提供路径：列出当前目录选项，可进入更深一级，选「开始」后才执行。它会运行 `scripts/list_dir.py`、`scripts/inventory_project.py`、`scripts/scan_project.py` 和 `scripts/syntax_check.py`，只读，不改项目文件。`ai-war-correspondent` 启用后先选今天、昨天、近3天、近一周或近一个月。它会运行 `skills/ai-war-correspondent/scripts/resolve_window.py`、`skills/ai-war-correspondent/scripts/fetch_news.py` 和 `skills/ai-war-correspondent/scripts/arrange_timeline.py`，按窗口检索并排成时间线。每则已确认新闻附原文链接；没有可靠来源的内容不写成已确认新闻。

## 新增一个技能

1. 建目录 `skills/<name>/`。
2. 写 `SKILL.md`：YAML 头里有 `name` 和 `description`，正文写步骤和输出格式。
3. 细节和例子放到同目录的单独文件，从 `SKILL.md` 链过去。
