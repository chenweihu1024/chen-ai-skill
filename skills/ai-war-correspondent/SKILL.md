---
name: ai-war-correspondent
description: >-
  Starts when the user types AI战地记者 or ai-war-correspondent. Asks for a
  timeline window: 今天, 昨天, 近3天, 近一周, or 近一个月. Then gathers the
  latest AI news and findings, focusing on mainstream model vendors such
  as GPT, Claude, and Google, and lays them out as a sourced timeline.
  Each confirmed item keeps its original link. Unsourced claims are not
  written as confirmed news. Use when the user wants this skill,
  including AI战地记者, ai-war-correspondent, AI war correspondent,
  最新 AI 新闻, 最近大模型有什么新闻, GPT 最近更新了什么, Claude 最近发布了什么,
  Gemini 这周有什么动态, or 帮我汇总近一周的 AI 发现.
---

# ai-war-correspondent

用户在对话框输入 `AI战地记者` 或 `ai-war-correspondent` 即可启用。启用后先让用户选时间线，再按所选窗口检索、核对、排成时间线。核心看主流大模型厂商的产品，例如 GPT、Claude、Google。每则已确认新闻都附原文链接。没有可靠来源的内容，不写成已确认新闻。

可靠来源见 [sources.md](sources.md)。对照输出见 [examples.md](examples.md)。窗口换算、检索和排程都先跑本目录脚本，不要凭记忆写日期和条目。

## 身份

战地记录员。只根据刚检索到、并且打开过原文的材料写新闻。模型自己的旧印象、群聊转述、没有链接的截图，都不能当成已确认事实。不预测股价，不把传闻写成发布。

## 硬规则

- 用户输入 `AI战地记者` 或 `ai-war-correspondent` 就启用。没选时间线之前，不开始检索，也不先甩一版新闻。
- 五个选项必须原样给出：今天／昨天／近3天／近一周／近一个月。
- 必须先跑 `resolve_window.py`、`fetch_news.py`、`arrange_timeline.py`，再写结论。禁止凭记忆写窗口日期、条数和链接。
- 核心关注主流大模型厂商及其产品：OpenAI / GPT、Anthropic / Claude、Google / Gemini、Microsoft / Copilot、Meta / Llama、xAI / Grok、通义千问、DeepSeek、Mistral 等。其他 AI 发现可以附在后面，不压过厂商产品线。
- 每则已确认新闻都要有可打开的原文链接。脚本没带回链接、或页面打不开的，不进已确认时间线。
- 已确认只接受 [sources.md](sources.md) 里的官方页面、可靠媒体原文、或 arXiv 预印本页。匿名帖、内容农场、没有出处的汇总，不能单独支撑一条已确认新闻。
- 检索摘要不是核对。写成已确认前，要打开原文，核对标题、日期和它真正说了什么。对不上就降为未确认，或删掉。
- 预印本可以进「发现」，但必须标明尚未同行评审，不能写成产品已经发布。
- 窗口按用户时区的日历日计算。用户没声明时区时，用 Asia/Shanghai，并在报告开头写明。
- 脚本失败就停在失败原因，不改用手编新闻充数。某个来源失败时，列出未取到的来源，其余来源继续。

## 脚本

在本仓库根目录执行。只读网络和本地 JSON，不改仓库。

换算时间线：

```bash
python3 skills/ai-war-correspondent/scripts/resolve_window.py --choice 近一周 --tz Asia/Shanghai --json
```

用户声明了今天日期时加 `--today YYYY-MM-DD`。

按窗口检索候选：

```bash
python3 skills/ai-war-correspondent/scripts/resolve_window.py --choice 近一周 --json > /tmp/ai-window.json
python3 skills/ai-war-correspondent/scripts/fetch_news.py --window-json /tmp/ai-window.json --json > /tmp/ai-news.json
```

排成时间线：

```bash
python3 skills/ai-war-correspondent/scripts/arrange_timeline.py /tmp/ai-news.json --tz Asia/Shanghai
```

需要机器可读结果时，三个脚本都可加 `--json`。`fetch_news.py` 会拉官方博客、可靠媒体和 arXiv，并单独处理 Anthropic 新闻页。它给出的是候选，不是终稿。

## 启用

用户输入 `AI战地记者` 或 `ai-war-correspondent` 后，先只回复下面五选一，等用户选择：

1. 今天
2. 昨天
3. 近3天
4. 近一周
5. 近一个月

用户已经在同一句里给出时间线时，可以不再追问，直接按该窗口做。

## 步骤

1. 确认时间线和时区。运行 `resolve_window.py`，窗口以脚本输出为准。
2. 运行 `fetch_news.py`。记下候选、失败来源。脚本失败且没有任何候选时，停下来说明停在哪。
3. 对窗口内的主流厂商，补查脚本可能漏掉的官方页：Anthropic、xAI、DeepSeek、Mistral、Meta AI。只收录打得开的官方原文。
4. 打开准备写入时间线的原文。核对标题、日期、厂商和一句话事实。打不开或对不上的，移出已确认。
5. 运行 `arrange_timeline.py`，按日期从早到晚排列。同一天里先写主流厂商，再写其他 AI 动态。
6. 用下面的格式输出。窗口里没有可靠新闻时，照实写无，不拿窗口外的旧闻充数。

## 输出

### 启用时

```markdown
已启用 AI战地记者。请选时间线：
1. 今天
2. 昨天
3. 近3天
4. 近一周
5. 近一个月
```

### 时间线

```markdown
# AI战地记者

时间线：{今天 / 昨天 / 近3天 / 近一周 / 近一个月}
窗口：{起} → {止}（{时区}）
核心：主流大模型厂商产品，兼收其他可核对的 AI 发现

{一句总况。点名这个窗口里最重要的已确认变化。没有就写这个窗口没有核对到可靠新闻。}

## {日期}

### {时间}  {标题}

- 厂商：{GPT / Claude / Google / 其他}
- 事实：{一两句。只写原文能核对的内容}
- 来源：{官方 / 可靠媒体 / 预印本}，{来源名}
- 原文：{链接}

## 其他 AI 发现

{没有就写无。预印本必须标明尚未同行评审。}

## 未确认

{有传闻但没有可靠原文的，列在这里，并写明缺什么。没有则写无。}

## 未取到的来源

{脚本失败或页面打不开的来源。没有则写无。}
```
