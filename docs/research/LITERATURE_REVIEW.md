# 研究索引：从论文线索到可检验决策

以下按问题组织 20 篇资料。1、5 结合图示与论文；其余按作者页、论文摘要或题录筛读。方法备选与实际运行分开列示。

## 调查任务与证据

1. [Interactive Platform for the Visual Analysis of Suspicious Communication Patterns](https://files.visualdslab.com/files/papers/2025-SusComVis-VAST-Challenge.pdf) — 日内模式和相似性并置。以 #378 检查首报异常是否可定位，按发送和提及时刻分别核实。
2. [RadioWave: Exploring Communication-Based Knowledge Graphs](https://scibib.dbvis.de/publications/view/1108) — 聚合与明细分离。以 #866、#867 检查原始端点保留。
3. [OVA – Oceanus Visual Analytics](https://scibib.dbvis.de/publications/view/1106) — 证据驱动的联动视图。作者的身份解释只作为待检验假设，核验用本地原文。
4. [LLM-Assisted Visual Analytics for Investigating Illicit Activities](https://research-portal.uu.nl/en/publications/llm-assisted-visual-analytics-for-investigating-illicit-activitie/) — 自动标签减轻阅读负担。这里用可回查的触发词和人工复核选项；外部模型未接入。
5. [Visual Analysis of Complex Temporal Networks Supported by Analytic Provenance](https://www.yuhanguo.me/files/mc3-paper.pdf) — 保存分析上下文。以刷新后恢复方案、笔记和引文测试。
6. [Evaluating Visual Analytics Systems for Investigative Analysis: Deriving Design Principles from a Case Study](https://faculty.cc.gatech.edu/~stasko/papers/vast09-eval.pdf) — 评价以完成调查任务为单位，记录错误和帮助次数。
7. [Jigsaw to Save Vastopolis](https://faculty.cc.gatech.edu/~john.stasko/papers/vast11-challenge.pdf) — 实体抽取、线索组织和证据回查。用引文编号串回完整记录。
8. [A Multi-Level Typology of Abstract Visualization Tasks](https://www.cs.ubc.ca/labs/imager/tr/2013/MultiLevelTaskTypology/) — 将“谁影响谁”拆为定位要求、比较回应、解释角色三步。

## 时序结构与社区

9. [Temporal Networks](https://arxiv.org/abs/1108.1780) — 将关系的方向与发生次序同时保留。静态相连的消息仍需时间检查。
10. [Temporal motifs in time-dependent networks](https://arxiv.org/abs/1107.5646) — 把时序相邻性作为约束。实际枚举严格先后且在时间窗内的消息对，允许中间插入其他发报。
11. [Motifs in Temporal Networks](https://arxiv.org/abs/1612.09259) — 同一组节点的不同边顺序可表达不同结构。这里采用接收端到下一发送端的局部计数，另做顺序置乱。
12. [Fast unfolding of communities in large networks](https://arxiv.org/abs/0803.0476) — 加权无向图做 Louvain；导向和正文在明细保留。通过四个随机种子重算。
13. [Community detection in graphs](https://arxiv.org/abs/0906.0612) — 群体解释依赖建图定义。把只计群内与两端关联两种口径分别标明。
14. [From Louvain to Leiden: guaranteeing well-connected communities](https://arxiv.org/abs/1810.08473) — 方法备选。当前以划分一致性衡量扰动；连通性及 Leiden 比较属于另一个检验。

## 文本证据与评估

15. [Algorithms for Non-negative Matrix Factorization](https://proceedings.neurips.cc/paper/2000/hash/f9d1152547c0bde01830b7e8bd60024c-Abstract.html) — 非负分解用于候选主题；主主题按权重最大项归入，详细模型沿用项目实现。
16. [Latent Dirichlet Allocation](https://www.jmlr.org/papers/v3/blei03a.html) — 混合主题模型可作后续对照。当前按一条消息一个主主题计算占比，#751 可检验多义损失。
17. [Reading Tea Leaves: How Humans Interpret Topic Models](https://proceedings.neurips.cc/paper/2009/hash/f92586a25bb3145facd64ab20fd554ff-Abstract.html) — 解释质量要看人能否判断主题。建议隐藏标签后对照原文归类和代表词。
18. [Optimizing Semantic Coherence in Topic Models](https://aclanthology.org/D11-1024/) — 词项一致性与分群稳定度是不同量。当前保留代表词和源记录供抽查。
19. [Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks](https://arxiv.org/abs/1908.10084) — 对同义转述可考虑句向量；#795→796 是词面匹配较弱的实际案例。当前用本地 TF-IDF 基线。
20. [Understanding the Behaviors of BERT in Ranking](https://arxiv.org/abs/1904.07531) — 排序机制值得单独检查。这里直接比较时间、词面、端点与组合排序，保留综合分失利样例。
