# chen-ai-skill

后续开发的 Agent Skills 放在这个仓库。一个技能一个目录：`skills/<name>/SKILL.md`。

## 已有技能

| 技能 | 做什么 |
| --- | --- |
| [keep-real](skills/keep-real/SKILL.md) | 把一篇文章里的大观点按权威材料重新看一遍。情绪句单独标出。每个大观点标明合理或不合理，并写上原因和出处。 |
| [keyboard-weather](skills/keyboard-weather/SKILL.md) | 用回滚、夜里提交和反复改动给仓库出一份键盘天气预报，指出哪条需求、哪个文件、哪组改动太密，需要先审视再动手。 |

在对话里点名技能。`keep-real` 要附上文章。`keyboard-weather` 可附上仓库路径和天数，不附则看当前仓库最近 14 天。

## 新增一个技能

1. 建目录 `skills/<name>/`。
2. 写 `SKILL.md`：YAML 头里有 `name` 和 `description`，正文写步骤和输出格式。
3. 细节和例子放到同目录的单独文件，从 `SKILL.md` 链过去。
