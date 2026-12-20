# chen-ai-skill

后续开发的 Agent Skills 放在这个仓库。一个技能一个目录：`skills/<name>/SKILL.md`。

## 已有技能

| 技能 | 做什么 |
| --- | --- |
| [keep-real](skills/keep-real/SKILL.md) | 把一篇文章里的大观点按权威材料重新看一遍。情绪句单独标出。每个大观点标明合理或不合理，并写上原因和出处。 |
| [keyboard-weather](skills/keyboard-weather/SKILL.md) | 用回滚、夜里提交和反复改动给仓库出一份键盘天气预报，指出哪条需求、哪个文件、哪组改动太密，需要先审视再动手。 |
| [java-acceptance](skills/java-acceptance/SKILL.md) | 按复述与人眼、三类测试、静态检查、安全、可观测性、灰度回滚，验收任意 Java 改动。 |
| [kotlin-acceptance](skills/kotlin-acceptance/SKILL.md) | 同样六个维度验收 Kotlin 改动，并额外看空安全、平台类型和协程取消。 |
| [java-backend-interview](skills/java-backend-interview/SKILL.md) | Java 后端模拟面试。先选校招、3 年或 5 年，可附简历，约 10 题后可选算法，再按 60/40 打分。 |
| [ai-agent-interview](skills/ai-agent-interview/SKILL.md) | AI Agent 开发模拟面试，流程与打分相同，题目围绕 Agent、RAG 和工具调用。 |
| [frontend-interview](skills/frontend-interview/SKILL.md) | 前端模拟面试，流程与打分相同，题目围绕 JavaScript、浏览器、框架和工程化。 |
| [ai-fullstack-interview](skills/ai-fullstack-interview/SKILL.md) | AI 全栈模拟面试，约 10 题覆盖前端、后端和模型应用。 |
| [android-interview](skills/android-interview/SKILL.md) | Android 客户端模拟面试，流程与打分相同，题目围绕生命周期、Handler、性能和稳定性。 |
| [function-check](skills/function-check/SKILL.md) | 只检查未提交改动里的函数：输入输出是否符合预期，有没有边界问题和会中断运行的异常。只提醒，不改代码。 |

这些技能可以点名，也可以在说到相关事情时自动用上。例如「这篇文章靠谱吗」会用到 `keep-real`，「我最近主要改动哪些文件」会用到 `keyboard-weather`，「我想面试 Java 后端」会用到对应的面试技能，「检查未提交的改动」会用到 `function-check`。`keep-real` 要附上文章。`keyboard-weather` 可附上仓库路径和天数，不附则看当前仓库最近 14 天。`java-acceptance` 和 `kotlin-acceptance` 要附上要验收的功能或文件，不附则看当前分支的改动。五份面试技能开始后，先选岗位难度，再决定是否提供简历。出题前会确认有没有 AI、Agent 或 LLM 相关经验。`function-check` 只看当前工作区还没提交的函数改动，检查完只提醒，不改代码。

## 新增一个技能

1. 建目录 `skills/<name>/`。
2. 写 `SKILL.md`：YAML 头里有 `name` 和 `description`，正文写步骤和输出格式。
3. 细节和例子放到同目录的单独文件，从 `SKILL.md` 链过去。
