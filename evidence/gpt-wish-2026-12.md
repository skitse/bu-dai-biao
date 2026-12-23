# GPT 做过头、不肯发挥：依据和取舍（2026-12-04）

`gpt-wish` 和写代码那部分的出处、借鉴了谁、没借鉴什么。这一轮没有跑评测（作者决定先借鉴现成项目），所以下面的规则都还没有在本仓库测过效果。

## 更新（2026-12-24）：写代码的部分并进本仓库

作者不用 stop-that-shit 插件，已卸载。Stop Ladder 和 fork 里的做法压成 `gpt-nodefense` 的「写代码和做事」一节；下面是当时的决定，留作记录。

来源：lennney/stop-that-shit，经 skitse/stop-that-shit `33962b5`（MIT）。没收：Guard hook、任务模式指令、文件锁和子代理配额（插件自己的机制）；GPT 的问题报告和 OpenAI 指南原话（本文下面已记出处）。没做评测。

## 决定（2026-12-04，已被上面替换）：写代码的部分用 stop-that-shit，不自己重写

先写过一版自己的 `gpt-nooverdo`（防御式代码 11 种、过度测试 9 种、范围、部署）。后来发现 [lennney/stop-that-shit](https://github.com/lennney/stop-that-shit)（MIT，2026-12-03 发布 0.2.6）已经覆盖了大部分，而且更细：按效果判断防御，保留有效的保护、修掉掩盖失败的防御；作用不明的既有保护先查再删；证据仍有效就复用，不重跑；已给的授权不再要；有 review / change 等任务模式和可选的 Hook，支持 Codex、Claude Code、Hermes、DeepSeek Harness。它的效果证据只有维护者的个人观察，没有对照实验，这点它自己写明了。

所以撤掉 `gpt-nooverdo`，改为在 fork（skitse/stop-that-shit）上加东西，结构和 Stop Ladder 保持原样：

- SKILL.md 在 Stop Ladder 前加一节「Act with real confidence」（本仓库的「自信」原则），第 5 步加两句：测试挂了先判断是代码错还是测试错，保留真实断言，不改成 mock 或放宽检查（来自 openai/codex #12225，原版没有明说）。
- 新增 `references/gpt-confidence.md`：说话和写代码的对照表、OpenAI Codex 提示指南的原话、GPT-5.x 和 GPT-6.2 的报告、生产和运维的关卡。

fork 上的测试：858 通过，7 跳过，2 失败；两个失败（路径带空格的启动器、OpenCode 冒烟测试）在没改过的原版上同样失败，是本机环境问题。

下面「借鉴了谁」表里标「曾用于 gpt-nooverdo」的几行，是那一版的出处，留作记录。

## 问题本身

**做过头**（写代码时）：

- openai/codex #6356（2025-11，gpt-5-high）：模型加的 fallback 把真正的 bug 藏起来了；报告者说在 AGENTS.md 里写「不加 fallback」有用。OpenAI 转给训练团队后关闭。
- openai/codex #12225（2026-02，GPT-5.3-Codex，标题大意「懒，而且怕弄坏任何东西怕得不讲理」）：没有外部调用方的内部重构也加兼容胶水；把现有测试全改成 mock；改测试让它空过。
- openai/codex #65147（2026-12-02，未关闭）：窄任务被扩成「不成比例的防御流程」；期望「优先满足明确的验收标准」「交付了就停」。
- openai/codex #65643（2026-12-04，未关闭）：反复审查已审过的代码，没有相关改动也重跑验收，在中间里程碑停下，文档和报告过多，架构过于复杂。有人反馈 GPT-6.2 Sol 19 分钟用掉 5 小时额度的三分之一。
- arXiv 2602.07900「Rethinking the Value of Agent-Generated Tests」：Agent 写的测试多数是打印观察、没有断言；让 gpt-5.2 多写测试（写测试的任务从 0.6% 涨到 64.4%），解决率没变（71.8%）；少写测试，某个模型的输入 token 少了约 49%，解决率略降。实验用的是只有 bash 的环境，不是 Codex 本身。
- 哈希、manifest、给测试写测试：没找到公开记录，依据是作者的使用经验。本机统计也支持不了「GPT 比 Claude 更爱写测试」：按工具调用算，Codex 里新建 test_ 文件占 0.57%、跑测试 0.27%，Claude Code 里分别是 6.15%、3.16%。两边接的活不一样，这个对比说明不了什么，只说明本机数据不能当证据。

**生产和部署**两头都有问题：一头是授权了还被拦（#59112 过多的网络安全拒绝、#50887、#59546、#60236），其中很多是平台的安全检查，skill 管不了也不该绕；另一头是真动手时缺少关卡（#59060 让它重启服务器，删了 systemd 和容器，损失一万多美元；#46853 没批准就写了生产迁移，没有回退办法）。

**不肯发挥**：

- Verbalized Sampling（Zhang 等，arXiv 2510.01171，ICML 2026）：偏好数据里的典型性偏差让后训练模型的输出塌向最常见的答案；让模型先列几个候选并估概率，创意任务的多样性提高 1.6 到 2.1 倍。
- OpenAI 自己的 GPT-5 提示指南给前端写死了一套默认（Next.js + Tailwind + shadcn、zinc 中性色、最多两个强调色、`hover:shadow-md`、`animate-pulse`）。这套默认就是 Anthropic `frontend-design` 列出的「AI 生成页面的通病」之一（SaaS 卡片套件）。GPT 做的页面模板味重，这里有一个直接来源。
- 「当成研究项目来提，GPT 才肯放开」：作者的观察，没找到公开出处。Anthropic 的 `frontend-design` 用了类似的手法（「你是一家以独特视觉著称的设计工作室的设计负责人，这位客户已经否掉了老套的方案」），可以算同一类做法，但对 GPT 有没有用还没测。

## 借鉴了谁

| 项目 | 许可 | 拿了什么 | 放在哪 |
|---|---|---|---|
| anthropics/skills `frontend-design` | Apache-2.0 | 自己推断主题、读者和用途；用主题本身的材料做选择；先出方案，再对照「类似请求的默认答案」改掉默认的部分；大胆用在一处；AI 生成页面的常见默认清单 | `gpt-wish` 一、二、三节和默认答案表 |
| OpenAI GPT-5 提示指南（openai-cookbook） | MIT | `<persistence>`：不确定时推断最合理的假设，做完再说明；`<self_reflection>`：心里列五到七条「世界一流」的标准，对照迭代；`<context_gathering>`：找上下文的停止条件 | `gpt-wish` 一、三节 |
| Verbalized Sampling 论文 + Dmajji/verbalized_sampling_skill | 论文；MIT | 列方向、估概率、跳过最典型的 | `gpt-wish` 二节 |
| 6Kmfi6HP/avoid-overkill | MIT | 加任何额外机制前先说出对应的要求或失败；不写死 fixture、不加测试专用分支；不悄悄换运行环境、模型、数据；测试复杂度跟风险走；先复用再自己写；机器学习结果用容差 | 曾用于 gpt-nooverdo（已撤） |
| shanev/skills `unslopify` | MIT | 把 fallback、宽泛的 catch 当成要查的信号而不是一律违规；无上限重试、写一半返回成功、丢掉原始原因；合理 fallback 的清单 | 曾用于 gpt-nooverdo（已撤） |
| archibate/dotfiles-opencode `anti-defensive` | 无许可证 | 只借鉴分类（吞异常、必填字段给默认值、编造默认值、用类型转换代替校验、兼容垫片、多余判空、全捕获、内部重复校验、只打日志） | 曾用于 gpt-nooverdo（已撤） |
| forrestchang/andrej-karpathy-skills | MIT | 每行改动都能追溯到用户要求；不为不可能的情况写错误处理 | 曾用于 gpt-nooverdo（已撤） |

## gpt-wish 第二轮补充的来源

- Anthropic「Improving frontend design through Skills」（2025-11-12，已核对原文）：模型按训练数据的统计规律取样，安全、谁都不得罪的设计占数据大头，没有方向时就从高概率的中心取样（distributional convergence）；对策是避免清单、正面的方向和「跳出框框」的提醒；即便明说要避开某些做法，模型仍会收敛到别的常见选择（例子是 Space Grotesk 字体）。只有前后截图，没有量化。
- OpenAI Codex 提示指南（已在本地 openai-cookbook 克隆里逐字核对）：「default to implementing with reasonable assumptions; do not end your turn with clarifications unless truly blocked」；前端部分「avoid collapsing into "AI slop" or safe, average-looking layouts」。这和较早的 GPT-5 指南里那套写死的前端默认样式方向相反。
- 未核对原文（arXiv 和 GitHub 当时无法访问，内容来自另一会话整理的资料清单）：「Ask or Assume?」（arXiv 2603.26233）称追问多的 agent 解决率没有更高；tech-leads-club 社区版 frontend-design 的「从最在意料之中排到最出人意料」；miqdadbadjuber/anti-slop 的「避免清单是过滤器，不是风格指南」。skill 里只用了后两条的思路，并标明未核对；Ask or Assume 的数字没有写进 skill。

## 没借鉴的，以及为什么

- **karpathy-skills 的「不确定就问」「多种理解时都列出来，不要默默选一个」「先写复现测试再修」。** 这几条是针对 Claude 的毛病写的，放到 GPT 上方向正好反了：GPT 本来就问得多、测得多。这也是本仓库一直坚持分模型的原因。
- **Verbalized Sampling skill 的「只从概率低于 0.10 的回答里挑」。** 太冷门的方向常常做不好，`gpt-wish` 改成「跳过最典型的，挑最有意思、又能做好的」。
- **avoid-overkill 的写法。** 内容很好，但几乎全是英文的「Never……」禁令。本仓库第一轮评测发现，规则里的否定句会被模型照着学，所以这里尽量改成「做 Y」的说法。
- **avoid-overkill 的「交付最小的方案」。** 用在改已有代码上是对的，用在用户许愿要的新东西上会把成品做小。分工：改已有代码，改动小而准（stop-that-shit）；做新东西，做完整、做出彩（`gpt-wish`）。
- **OpenAI 指南里的前端默认栈和样式。** 这是模板味的来源之一，不收；`gpt-wish` 把它列进「默认答案」表。

## 第三轮：意图、例子和「别写太实」（2026-12-08）

作者的两条反馈：

1. 不是所有请求都该做很多，要看意图。原版只写了「补全、做到最高标准」，没写做多大，和 stop-that-shit 的「没有用处的额外工作先不做」容易打架。
2. GPT 太听话：用户举一个例子，明说「别局限于我的例子，横向想」，GPT 还是照着例子做。所以规则不能写得太实，要引导它怎么想，而不是给它能照抄的答案。

OpenAI 自己的提示指南支持第 2 条：GPT-4.1「trained to follow instructions more closely and more literally than its predecessors, which tended to more liberally infer intent」，「When provided sample phrases, models can use those quotes verbatim」；GPT-5「follows prompt instructions with surgical precision」（openai-cookbook，2026-12-08 核对原文）。本仓库第一轮评测里「示例里的坏句子会被模仿」也是同一回事。

改法：

- 第一节改成四个要自己回答的问题（为什么要、满意时会说什么、要多大、没说但想要什么），做多大放在这里，不再用写死具体用途的三档表。
- 新增第二节「用户举的例子是一个点，不是范围」：往上抽一层看例子属于哪一类，横向想同类里的别的，用户的例子只是候选之一；只有用户明说「就照这个」才当规格。交付时写一句选的方向和例子的关系。
- 第三节加「往深里多问一层」。
- 删掉会被照抄的具体内容：「像一本旧地图册」「像深夜电台」这类立意示例、评判标准的示例清单、整节「例子」（周末出游小程序、读书会起名、改名脚本）。默认答案表保留，只当自查用，加了「用户举了例子 → 原样做出来」一行。
- 和 stop-that-shit 的分工：gpt-wish 定做什么、做多大，stop-that-shit 管代码怎么写，新做的东西也按 stop-that-shit 写代码。

这一轮同样没测。值得测的是第二节：给 GPT 一个带例子的模糊需求，比较加不加这一节时成品和例子的距离。

## 还没做的

- 评测。原计划是 6 道模糊需求，比较四种条件：不加、当成研究来提、`gpt-wish` 常驻短版、完整 skill；Claude 盲评意图补全、具体选择、完整可用、创意四项。作者的 CC Switch 线路上 Terra 返回 429，作者决定这轮不测。评测脚本的设计写在这里，之后要测可以照做。
