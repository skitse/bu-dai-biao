# Gemini、GLM、Kimi、Qwen、MiniMax、豆包：证据和取舍（2026-12-24）

复查：2027-02-24，或任一家出新的旗舰模型时。清单在 `references/gemini.md`、`glm.md`、`kimi.md`、`qwen.md`。

## 当时的最新版本

Gemini：`gemini-helium`（12-18），此前 4 Neon、Hydrogen、Carbon、Argon。千问：qwen4-max（11-16）、qwen4-35b-a3b。GLM：5.4（11-23，日期来自媒体）。Kimi：K3.2 Flash（12-22），旗舰 K3.1 Pro。MiniMax：M4（12-03）。豆包：Seed 2.2 Turbo（12-15）。

## 语料

| 语料 | 内容 | 许可 | 局限 |
|---|---|---|---|
| DeSlopBench <https://huggingface.co/datasets/yenanjing/DeSlopBench> | 同题 80 题四类文章；Gemini 4 Hydrogen、3.8 Flash、GLM-5.3、GPT-6.2、DeepSeek V4.1 各 80 篇，配人类文章 | CC BY 4.0 | 经第三方中转调用，没法验证是不是那个模型。科普类的「人类参考」读着像 AI 写的，公文类照抄真文件，所以人类对照只用商业评论和随笔 40 题 |
| SoloEnt 测评页 <https://benchmark.soloent.cn/> | 多模型同题同章纲的小说 | 页面写明未经许可不得转载或引用，这里只存统计数，例句自拟 | 每个模型只有 2–9 个作品 |
| wdndev/webnovel-chinese、qwertyuiopasdfg/Chinese-web-novel | 人类网文对照 | 标 Apache-2.0，原文版权不明 | 题材和年代对不齐 |
| bdubxdev/GLM-5.3-Flash-Distill-MCFT-Dataset | GLM 技术说明 131 条 | 未声明 | 只有 3 个提示词 |

现成的去 AI 味仓库里没有一个带这几家最新版的中文实测。ranjiao/shuorenhua（MIT）的模型画像对 Kimi、Qwen 明写没有可靠结论；XuJing-team/xujing-rp-prompts 的许可证排除 Claude 使用，没有采用。

## 评论和随笔：几家放在一起

每格是命中篇数比例，40 题。

| | 人类 | Gemini 4 Hydrogen | Gemini 3.8 Flash | GLM-5.3 | DeepSeek V4.1 | GPT-6.2 |
|---|---|---|---|---|---|---|
| 不是／并非……而是 | 15% | 25% | 42% | 72% | 75% | 45% |
| 真正 | 8% | 62% | 58% | 60% | 60% | 25% |
| 往往 | 0% | 52% | 70% | 18% | 40% | 32% |
| 不再（仅仅／是） | 2% | 20% | 20% | 15% | 12% | 5% |
| 不仅……更／还 | 15% | 30% | 38% | 5% | 0% | 2% |
| 破折号 | 35% | 30% | 28% | 92% | 68% | 0% |
| 分号 | 32% | 35% | — | 57% | 43% | 90% |

## 小说：Gemini 和 Qwen

见两份清单里的表。其他 6 个模型和人类的对照支持「瞬间、紧接着、硬生生、死死」偏多是 Gemini 的特征，叠字状语 Gemini 和 Qwen4 Max 都多。

## 没找到

- 这几家的中文学术写作清单：一家也没有。
- MiniMax 的可统计中文原文：没有。只有一篇单人测评说 M4 破折号和「仿佛」多（<https://post.smzdm.com/p/aqrkxd6p/>），不单独建清单。
- 豆包 Seed 2.x 的写作原文：没有。网上整理的多是聊天话术，而且是让豆包自己列的。

要补上这些空格，得用各家接口按固定中文题目采样。
