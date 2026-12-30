# 学术改稿来源与取舍 · 2026-12-30

原有项目和许可证见 [SOURCES](../SOURCES.md)，前次逐项评议见 [学术写作审计](../evidence/academic-audit-2026-11.md)。本次按现有 skill 更新，未重做语料调查。新增例子都是教学示例。

- [HoneyMeta/ai-check-skills](https://github.com/HoneyMeta/ai-check-skills) 92ddd36，MIT，v0.12.0。对照其 SKILL.md、CHANGELOG 和本机旧版说明，保留整篇文件处理与逐段改写的分工。新版可选的作者旧稿比较不设为依赖。原有正则的来源版本仍见 SOURCES。复查：2027-03-30。
- [ICMJE 稿件准备建议](https://www.icmje.org/recommendations/browse/manuscript-preparation/preparing-for-submission.html) 的参考文献部分用于核对原始来源和归属。[STROBE 横断面研究清单](https://www.strobe-statement.org/download/strobe-checklist-cross-sectional-studies-pdf) 第 16、19、20 项用于核对估计值、局限与解释。只借用原则，未复制文本或采用第三方代码，未核实这两份网页的再分发许可。医学报告规范不作为其他学科的格式要求。
- 审稿时保留了名词堆叠、文本细读、比较条件和引文分组的建议。舍弃每句必须带统计量、按方法名称分配因果动词、把缺出处的结论转成作者观点等建议。引用不能替代证据，观察到的差别也不自动解释原因。
- 本地复现：交换处理组 12% 和对照组 8%，paper_check.py compare 仍报告未发现明显走样。它比较数字集合。另查数字与对象的对应关系。未做模型效果评测或整篇文档导出测试。

## 跨学科语料

[筛选、案例取舍和统计](../evidence/academic-2026-12/README.md)记录了期刊来源和未取得的材料。[ydli-ai/CSL](https://github.com/ydli-ai/CSL) 0f1ac0626d584cd3c72f8be26d329eb4f967cfd0，2023-06-19，项目标注 Apache-2.0。只取基准数据做写法统计和例句定位。分学科改法是本项目的编辑判断，原作者没有给这些句子标注 AI 身份。

## 多模型同题改稿

[配对方法、候选池与案例裁决](../evidence/paired-2026-12/README.md)。[TaoZhen1110/CUDRT](https://github.com/TaoZhen1110/CUDRT) 6909dcfe85724c14db187bf6b32060d3ff1399f1，未见可确认原稿再分发权的许可。读取公开数据和提示词源码，未执行仓库脚本。R1 扩充为本项目自行编写。[Zhiyin 回答](https://huggingface.co/datasets/zake7749/chinese-writing-benchmark) 标注 Apache-2.0，[评审集](https://huggingface.co/datasets/zake7749/chinese-writing-bench-judgements) 标注 CC BY-NC-ND 4.0。仅列统计和原始位置。模型、任务、版本不可互换。
