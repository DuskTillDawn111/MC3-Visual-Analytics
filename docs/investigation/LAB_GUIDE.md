# 调查实验室使用与复现

## 开始一次调查

在仓库根目录用 PowerShell 7 执行 `pwsh .\start.ps1`，访问 [本地工作台](http://127.0.0.1:8000/)，打开顶部 **调查实验室**。新环境先按[项目首页](../../README.md)执行 setup。已有环境更新源码后先重建前端，按本机服务的启动方式停止旧实例，再重新启动。临时检查端口与正式端口的浏览器本地存储相互独立。

1. **身份编织**：打开“易碎货箱与照片”。从空心圆沿箭头读收发方向。先看原始图，再单选 Sam、单选 Kelly、同时选中两组。相邻衔接依次为 0、2、1、3。选择 #443 看 Kelly 的自述，对照 #446 对照片的归属。下方可查案例日以外的新增衔接。切到“西南设备转移”，尝试 Liam 映射后读 #519 与 #721 的互发冲突。
2. **信息接力**：检索 `#442`，调整 1–30 分钟窗口，切到“仅时间”或“断点”。按编号查找的结果包括该编号出现在前文或后文的通信对。选中一行，右侧同时显示两条原文；正文相似度条与综合分分列。
3. **行动双时轴**：选择 Nadia Conti，26 条直接通信中共提取 15 次正文时刻。#529 的发报时刻为 08:18，提议会面时间为次日 22:00；点 #535 核对回复。右侧展开自动提取，查看原文片段及相关事件。
4. **群体潮汐**：点击 10 月 6 日首报，核对 #378。第一张矩阵的色块按全矩阵最高日计数缩放；第二张按各群群内通信计算主题占比。选择任一非空色块，进入对应编号的检索结果。分周重算另列成员。
5. **证据检索**：普通搜索可输入 `#378`、`#CR-7844`、`Nadia 西南`，多个词取交集。优先查看重复正文或自称待核，展开对读。离线助手按词典、中文双字片段与英文匹配，在 15 段已有研判中返回最多 3 段及引用。切换直接检索时读者可继续使用原文筛选。
6. **四题研判**：点击编号核对各段依据。第三题展示 7 个比较主体的全期与分周候选，悬停查看样本和直接往来。点击题目下的入口继续探索。

右侧编号带箭头时会进入主工作台并清空主工作台的旧筛选；回到实验室可继续阅读。收藏、复核标记、调查笔记随“保存快照”一起记录，按数据 SHA-256 在当前站点保存一份，下一次保存覆盖这一份。跨机器交流用“导出引文”，其中包含笔记和复核意见，分享前请检查内容。快照恢复从本机读取，导出的 JSON 用于外部查阅。

## 调用链与数据范围

`App.vue → InvestigationLab.vue → /api/investigation + /api/conversations?minutes=30`。第一次进入实验室加载两份数据，窗口、关键词及映射在本机切换。`backend/app/investigation.py` 组合 `quality.py` 的原文标记、`graph.py` 的分群、`topics.py` 的主题、`conversations.py` 的假设枚举以及 `briefs.py` 的研判与候选表。复现输入为原始 ZIP 和[七个案例](../../data/annotations/conversation_cases.json)。调整案例、抽取规则或数据后重启后端，以刷新进程内缓存。

普通引文 JSON 包含当前对读、收藏和复核条目；身份编织另含当前案例和冲突；四题研判另含当前题各段及其引用。检索命中总数与实际导出的引文数分别统计。全量分析档案由下方脚本生成。

## 分析复现

以下为 Windows PowerShell 7 命令。在项目根目录执行。脚本写入 `work/`，数据图写入 `docs/investigation/`；复核空表每次重新生成，已填写的表请用独立文件名保存。

```powershell
$py = '.\.venv\Scripts\python.exe'
& $py -m scripts.audit_messages
& $py -m scripts.evaluate_conversations
& $py -m scripts.study
& $py -m scripts.export_investigation
```

|输出|内容|
|---|---|
|`work/message-audit.json`|584 条原文、端点、时间、线索片段、许可、标记及重复记录编号|
|`work/study/results.json`|数据指纹、12 组分区对照、7 组映射检查、随机与置乱对照、10 组后文排名、抽样编号|
|`work/study/review-blank.csv`|60 对独立复核空表，操作见[复核协议](VALIDATION_PROTOCOL.md)|
|`work/study/investigation.json`|完整原文索引、分日分群、分周成员、主题、身份方案、四题引文和候选表|
|`docs/investigation/q1.svg` 至 `q4.svg`|[四题答案](ANSWERS.md)中的矢量数据图，支持 `--figures 1 2` 选择题号|

## 工程验证

先在根目录执行后端测试和前端构建，再启动服务；Edge 浏览器测试从 `frontend` 运行。`MC3_BASE_URL` 按实际端口设置。基准脚本加 `--lab` 后写入研究目录，默认命令仍用于原工作台。

```powershell
& .\.venv\Scripts\python.exe -m pytest backend/tests -q
Push-Location frontend
npm run build
Pop-Location
pwsh .\start.ps1
$env:MC3_BASE_URL = 'http://127.0.0.1:8000'
Invoke-RestMethod "$env:MC3_BASE_URL/api/health"
Push-Location frontend
node tests/identity-weave.mjs
node tests/network-labels.mjs
Pop-Location
& .\.venv\Scripts\python.exe -m scripts.benchmark --lab
```

[实验结果](../research/IDENTITY_EXPERIMENT.md) · [视觉评审](../research/IDENTITY_VISUAL_REVIEW.md) · [验收矩阵](../research/INNOVATION_MATRIX.md) · [同类方案](../research/COMPETITOR_REVIEW.md) · [研究索引](../research/LITERATURE_REVIEW.md)
