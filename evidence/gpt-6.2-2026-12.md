# GPT-6.2 的证据（2026-12-04）

`references/gpt-codex.md` 里 GPT-6.2 两条（A10、A11）和版本说明的出处。

## 结论

- 社区普遍说 6.2 的防御腔重，而且换了形式：把用户的话说大再反驳、替用户裁定证据够不够、主动补反方和免责。
- 没有人公布过 6.2 的同题统计。「6.2 比 6.1 更重」目前只是使用者的体验，包括本仓库作者的体验。
- 本机的 6.2 数据被 `gpt-nodefense` 污染了，测不出原始强弱。

## 社区

| 来源 | 时间 | 说了什么 | 类型 |
|---|---|---|---|
| OpenAI 论坛「Serious Regression in Pragmatic Understanding and Steerability in GPT-6.2」<https://community.openai.com/t/1422297> | 2026-11-28 | 主动加限定、反方、举证责任；moving the goalposts。引 6.2 原话：「this still does not prove your hypothesis is definitively correct」 | 个人体验，未附对话记录 |
| OpenAI 论坛「GPT-6.2 regressions (Nov 23–30)」<https://community.openai.com/t/1422919> | 2026-11-30 | 第 4 节：过度防御、scope expansion（把用户观点扩大再反驳）、unnecessary balancing；说这是 GPT-5.6 的老毛病回来了 | 个人体验，作者说没有完整计数 |
| 虎嗅「GPT-6.2『拉』了」（网易转载）<https://www.163.com/dy/article/LC289F0K051188EA.html> | 2026-11-18 | 转述开发者 Theo：Astra 的文字有「很多防御性文案和莫名的口语表达」 | 二手转述 |
| 百度智能云「GPT-6.2 Experience Review」<https://intl.cloud.baidu.com/en/article/10881586> | 11-26 | defensive over-explanation、disclaimers attached；一句话的问题回四五段 | 评测者印象，没有数据 |
| linux.do「gpt 这个不说人话有办法解决吗」「都说 GPT6.2 系列是蛆」 | 2026-11 | 标题和搜索摘要显示在讨论 6.2 不说人话 | 正文 403，没读到 |

## 论文

- Liao 等，arXiv 2610.11355「Defensive Writing in GPT Models」（2026-10）：让模型改写论文段落，统计无依据的限定（每百词）和被撤回、被削弱的原文论断。GPT-6-Astra 最高：撤回 7.9%，削弱 38%；GPT-5.6-Sol 撤回 0.6%，削弱 27%；Claude Sonnet 5 削弱 15%。AI 审稿人给防御性改写打分更高，人类读者觉得更难读。论文早于 6.2，没有 6.2 的数字。打标签的是 LLM。
- Chang，arXiv 2610.36717「A Harness Reducing over-Defensive Writing in Agents by Isolating Objections」（2026-10）：用 GPT-6.1 Sol 写 25 份报告。直接写：过度防御 59 处；只加「Avoid defensive writing」：7 处，但无依据的事实从 2 处涨到 51 处，保留的论断 78%；先让审稿 agent 提问题、筛掉不必要的、再在新上下文里写：2 处，无依据事实 0，保留 93%。打分的是 LLM，没有人工复核。

第二篇对本仓库的意义：一句禁止指令能压住防御腔，但模型会拿编出来的内容填空。这和本仓库第一轮评测「只给指令时把该留的风险也删了」是同一类问题，所以 GPT 改稿要读带例子的核心层，`gpt-nodefense` 也给了示例回答。

## 本机数据为什么不能用

本机 `~/.codex/sessions` 里有 92 个 GPT-6.2 会话（6.2-Sol 86 个，6.2-Astra 6 个，2026-11-07 到 11-30），其中 91 个的上下文里已经有 `gpt-nodefense` 那一段（2026-11-11 写进 `~/.codex/AGENTS.md`）。

加了规则之后的数字（每 10 万汉字；`evidence/tools/compare_62.py`）：

| 指标 | 6-Astra | 6.1-Sol | 6.2-Astra（加规则） | 6.2-Sol（加规则） |
|---|---|---|---|---|
| 含否定的句子 | 36% | 37% | 17% | 17% |
| 尚未 | 64 | 65 | 7 | 17 |
| 不代表 + 不能证明 | 10 | 65 | 0 | 0 |
| 收据 | 29 | 0 | 0 | 0 |
| 我会 | 95 | 184 | 179 | 141 |
| 加粗 `**` | 1132 | 2032 | 2295 | 2101 |

这张表说明规则压住了被点名的词（不代表、收据），没点名的「我会」和加粗照旧。它不能说明 6.2 本身比 6.1 轻或重：模型和规则同时变了。6.1-Sol 这一列只有 0.9 万字，波动大。

要测原始 6.2，需要临时去掉 AGENTS.md 里那一段，用同一组题各跑一遍。这要花用户的 token，还没做。
