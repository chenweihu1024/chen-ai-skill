# 什么算可靠来源

AI战地记者只用下面这些材料写「已确认新闻」。检索脚本覆盖其中大部分入口；脚本没覆盖到的厂商，要补开官方页。

## 可以用

- 当事厂商的官方新闻、官方博客、官方文档、版本说明、状态页。例如 OpenAI News、Anthropic News、Google AI Blog、Google DeepMind Blog、Azure / Microsoft 官方博客、Qwen Blog、Hugging Face Blog。
- 可靠媒体自己采写并给出原文页的报道。例如 The Verge、TechCrunch、WIRED、MIT Technology Review、The New York Times、BBC、Ars Technica。
- arXiv 上的论文页。只作为「发现」，并标明预印本、尚未同行评审。
- 有姓名、有职务的人，出现在上述官方渠道上的原话。

脚本当前会取的入口：

- 官方：OpenAI News RSS、Google AI Blog RSS、DeepMind RSS、Google Developers Blog、Hugging Face Blog、Qwen Blog、Azure Blog、GitHub Changelog、NVIDIA Blog、AWS Machine Learning Blog、Meta Engineering、Anthropic sitemap 与新闻页。
- 媒体：The Verge AI、TechCrunch AI、WIRED AI、MIT Technology Review AI、NYT Technology、BBC Technology、Ars Technica。综合科技源会先按 AI 关键词过滤。
- 发现：arXiv cs.AI、arXiv cs.CL。RSS 当天没有条目时，改用 arXiv API 按提交时间取最近论文。预印本每个分类默认最多保留 8 篇，优先留下点名主流厂商的。

xAI、DeepSeek、Mistral、Meta AI 若脚本没有稳定 RSS，就在核对阶段补开它们的官方新闻页。打得开、日期落在窗口内，才能进已确认。

## 不能单独用来确认

- 匿名帖、群聊、朋友圈、没有出处的转述。
- 内容农场、洗稿站、搜索引擎堆出来的「速览」。
- Hacker News、社交媒体热帖本身。它们只可用来发现线索，确认仍要回到官方页或可靠媒体原文。
- 模型自己的旧印象。
- 打不开的链接，或只有标题、没有正文的页面。

## 窗口怎么算

按用户时区的日历日，含首尾：

- 今天：当天
- 昨天：昨天当天
- 近3天：今天往前共 3 个日历日
- 近一周：今天往前共 7 个日历日
- 近一个月：今天往前共 30 个日历日

日期对不上窗口的条目，不写进该次时间线。
