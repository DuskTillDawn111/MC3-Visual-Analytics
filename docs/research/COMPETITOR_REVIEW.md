# MC3 方案与参考系统评审

[官方题目](https://vast-challenge.github.io/2025/MC3.html)要求识别日内规律、影响关系、群体与主题、可能复用的化名，以及针对 Nadia 的证据判断。[官方议程](https://vast-challenge.github.io/2025/)列出 MC3 每日通信创新奖和工具与编码整合荣誉提名。公开材料提供设计对照，世界排名和领先幅度缺少统一测量。

|参考|核对层级|可视编码、交互与计算|本项目取舍|
|---|---|---|---|
|[SusComVis](https://visualdslab.com/papers/SusComVis/)，MC3|论文、实图、公开仓库局部源码|左半屏为按日方块，右侧为人物时间及关系；矩阵、主题和原文辅助。日条展开、可拖动提示；相似性与文本标注结合。|固定十四日列，首报时刻可点击；把正文时刻放在另一条轨道。原始发送小时在 08–14 时，晚间会面从正文查。|
|[RadioWave](https://scibib.dbvis.de/publications/view/1108)，MC3|论文摘要|区分聚合图、明细图、时间线和消息。|通信投影定位群体，原始关系检查核对推断边，实验室从事件编号跳转。|
|[OVA](https://scibib.dbvis.de/publications/view/1106)，MC3|论文摘要|通过协调视图追踪影响关系、事件与化名，强调从证据出发。|先看原始端点，逐项试映射，展示由此新增的衔接与自环。|
|[Utrecht 团队](https://research-portal.uu.nl/en/publications/llm-assisted-visual-analytics-for-investigating-illicit-activitie/)，MC3|论文摘要|环形像素总览、热力图与模型标签辅助辨认群体。|保留线性时间阅读方向和原文匹配片段。当前离线检索围绕已写明的段落与编号工作。|
|[Vis4Sense](https://vis4sense.github.io/vast-2024-mc3/)，2024 MC3|论文、实图、仓库已有交互记录|1366 宽时三列约 330/515/515，选择 Bennett-Kirby 使分量从 4782 变 1，底部记录选择。|把状态关联到数据指纹；快照保留比较对象、检索、笔记和复核意见。|
|[BAIT](https://github.com/tilidev/BAIT-VAST2025)，2025 MC2|演示帧、仓库|对照偏差与调查上下文；参考同屏比读的空间分配。|同文不同端点直接上下对读，按副本定位。|
|[Attio Reporting](https://attio.com/platform/reporting)|项目已有实图与交互记录|深色正文，控件轻边框，下钻到记录。|用细边框和局部强调区分操作与解释，蓝色只集中于数据画布。|
|[Cosmograph](https://run.cosmograph.app/public/d82da4c7-486b-42c2-b3bb-d9bf45ba02eb)|项目已有操作记录|249 节点、642 边的缩放，窄工具条与局部图例。|遮挡测试按实际 SVG 字宽和节点轮廓定位，默认优先显示八个高参与节点。|
|[Hex Explore](https://learn.hex.tech/docs/share-insights/explore)|产品文档与实图记录|图形切换与输入控件紧凑排列。|实验室横排六项任务，快照和引文操作常驻。|

界面记录详见 [前端调研](../FRONTEND_DESIGN_RESEARCH.md)。本地核查：BAIT 根许可 MIT，andresdlp05/vast-2025 为 GPL-3.0；SusComVis 和 FishBiasLens 根目录未见授权文件。外部作品仅作方法和视觉参考，本实现使用本仓库的 Vue、D3 和官方图数据。摘要级项目保留为方法比较，交互体验需取得可运行版本后另测。
