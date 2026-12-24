# 暗潮寻踪 · MC3 Visual Analytics

暗潮寻踪是基于 IEEE VAST Challenge 2025 Mini-Challenge 3 官方数据的可视分析工作台，用于探索通信模式、群体联系、化名线索与人物活动。系统将关系图、时间视图和原文证据联动，支持从分析发现回到具体通信、事件及关系记录。

项目采用 Vue 前端与 FastAPI 后端，支持本地运行及 HTML / JSON 分析档案导出。启动本地服务后，打开[四页调查界面](http://127.0.0.1:8000/guided)。[原版星图](http://127.0.0.1:8000/sky)与[原分析工作台](http://127.0.0.1:8000/desk)有独立入口。详见[四题答案与数据图](docs/investigation/ANSWERS.md)和[工作台使用指南](docs/investigation/LAB_GUIDE.md)。

## 四页调查界面

1. **案件调查**。按四个日期回放 Nadia 的关键通信，点击箭头对读原文。行动双时轴区分发送时间与正文提及的时间。
2. **通信星图**。滚轮缩放，放大后拖动平移。点选两名主体查找时序路径，框选亮星或按住 Shift 点选可追踪一组主体。时间滑块控制累计范围，时段分布与群体主题沿用所选通信，点击色块核对对应原文。
3. **化名推演**。分别切换 Sam 和 Kelly 两组映射，核对 #443 的照片与 #446 的上报。选中两组后，四条通信之间的衔接从 0/3 变为 3/3。进入身份编织复查其他案例，或通过信息接力和 Boss 假设检验其他解释。
4. **调查结论**。依次查阅四问的图表、分析和原文编号。全局证据检索覆盖 584 条通信。工具菜单提供笔记、快照、引文 JSON 与四题案卷 HTML。

**试验身份合并**。在星图选择「合并推演」，将一颗星拖到另一颗星上，也可以依次点选。系统枚举外部联系人发给署名 A、署名 B 再向外发出的通信，以及反向的情况。只计十分钟内严格先后、正文不同的通信对。金色虚线表示假设下的时序衔接。点选一对检查内容是否相关，同时核对合并后会成为自环的直接互发记录。原始通信保持各自署名。

**分支回查**。打开「调查路径」返回先前的选择，再尝试另一组假设，用「对比」查看记录差异、衔接与冲突数。撤销和重做支持 Ctrl+Z、Ctrl+Y。用「工具 → 保存快照」在当前浏览器保存路径和笔记，恢复时使用同一服务地址。

在项目根目录执行 `& .\.venv\Scripts\python.exe -m scripts.preview_constellation` 可单独启动 [8145 预览入口](http://127.0.0.1:8145/)。完成前端构建后，在 frontend 目录运行 `node tests/guided-preview.mjs` 和 `node tests/atlas.mjs`，分别验证四页流程和星图交互。验证主服务时将环境变量 `MC3_PREVIEW_URL` 设为 `http://127.0.0.1:8000/guided`。

[实验与对照](docs/research/IDENTITY_EXPERIMENT.md) · [视觉与运行核验](docs/research/IDENTITY_VISUAL_REVIEW.md) · [独立复核协议](docs/investigation/VALIDATION_PROTOCOL.md) · [研究资料](docs/research/LITERATURE_REVIEW.md)

## 功能概括

- **证据调查**：按四个阶段梳理 Nadia 的活动，通过关系画布、时间轨道和原文阅读器核查八条引用，保存阅读状态并导出调查档案。
- **通信模式**：通过每日趋势、14 × 24 小时热力图和有向关系图探索通信分布，按日期、小时、主体及关键词筛选，查看异常时段与对应消息。
- **群体与主题**：结合社区划分、有向邻接矩阵和 TF-IDF + NMF 主题模型，比较群体的通信联系、主题分布及代表原文。
- **身份与事件**：比较人物或船舶的化名候选，查看特征贡献、分时段画像、人员与船舶角色，以及事件时间线和支撑通信。
- **分析导出**：导出筛选范围内的消息、证据及图表，生成可离线阅读的 HTML 报告和 JSON 数据。

## 技术栈

| 层次 | 技术 |
| --- | --- |
| 前端 | Vue 3、TypeScript、Vite、D3、ECharts |
| 后端 | Python、FastAPI、Uvicorn、Pydantic |
| 数据分析 | NetworkX、scikit-learn、pandas |
| 验证 | pytest、Playwright、vue-tsc |
| 本地运行 | PowerShell 7 启停脚本、FastAPI 托管前端静态资源 |

## 项目结构

```text
MC3-Visual-Analytics/
├── backend/
│   ├── app/                  数据索引、API 与分析算法
│   ├── tests/                后端测试
│   └── requirements.lock.txt Python 依赖锁定文件
├── frontend/
│   ├── src/                  Vue 工作台、图表、筛选状态与报告导出
│   ├── tests/                浏览器交互与界面回归脚本
│   └── package-lock.json     前端依赖锁定文件
├── data/
│   ├── raw/                  官方原始数据 ZIP
│   └── processed/            可重建的数据表与质量报告
├── scripts/                  环境准备、数据核验与分析导出脚本
├── tools/                    原始图数据预处理程序
├── docs/
│   ├── README.md             文档分类导航
│   ├── archive/              历史验收与旧版分析快照
│   └── screenshots/          分析与交互验证截图
├── releases/README.md        GitHub Releases 下载与校验索引
├── PROJECT_SPEC.md           项目任务说明
├── start.ps1                 启动本地服务
└── stop.ps1                  停止本地服务
```

运行时的虚拟环境、前端依赖、构建目录及 `work/` 日志目录由本机生成，已在 `.gitignore` 中配置。

## 本地运行

准备 **Python 3.11、Node.js 24、npm 和 PowerShell 7**。在 Windows PowerShell 7 中执行：

```powershell
git clone https://github.com/DuskTillDawn111/MC3-Visual-Analytics.git
Set-Location MC3-Visual-Analytics
pwsh -NoProfile -ExecutionPolicy Bypass -File .\scripts\setup.ps1
pwsh -NoProfile -ExecutionPolicy Bypass -File .\start.ps1 -OpenBrowser
```

`setup.ps1` 创建 Python 虚拟环境、安装锁定依赖、重建数据表、构建前端并运行后端测试。首次准备完成后，日常使用直接运行 `start.ps1`。

浏览器访问 **<http://127.0.0.1:8000/>**。FastAPI 在同一端口提供网页与 API，启动脚本会在后台运行服务。健康检查地址为 <http://127.0.0.1:8000/api/health>。

停止服务：

```powershell
pwsh -NoProfile -ExecutionPolicy Bypass -File .\stop.ps1
```

## 本地开发

完成环境准备后，在项目根目录停止已有服务，再分别打开两个 PowerShell 7 终端。

后端：

```powershell
& '.\.venv\Scripts\python.exe' -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload --reload-dir backend
```

前端：

```powershell
Set-Location frontend
npm run dev
```

开发页面为 **<http://127.0.0.1:5173/>**，Vite 将 `/api` 请求代理到本地后端。

## 测试与数据复现

在项目根目录运行后端测试：

```powershell
& '.\.venv\Scripts\python.exe' -m pytest backend/tests -q
```

前端类型检查与生产构建：

```powershell
Push-Location frontend
npm run build
Pop-Location
```

浏览器回归使用本机 Microsoft Edge。启动服务后，在项目根目录执行：

```powershell
pwsh -NoProfile -ExecutionPolicy Bypass -File .\start.ps1
Push-Location frontend
$env:MC3_BASE_URL = 'http://127.0.0.1:8000'
npm run test:e2e
node tests/case-study.mjs
Pop-Location
```

更多专项检查位于 `frontend/tests/`，已有验证结果及检查范围见 [项目验收](docs/FINAL_PROJECT_AUDIT.md)。

项目保留官方提供的合成竞赛数据，故事主要时间范围为 2040 年 10 月 1—14 日。原始图包含 **1,159 个节点、3,226 条边及 584 条通信**；通信投影覆盖 **41 个参与实体和 217 个有向连接**。系统直接读取 `data/raw/MC3_release.zip`，按原始 ID 建立证据索引，并保留数据质量检查结果。

重建处理表与质量报告：

```powershell
& '.\.venv\Scripts\python.exe' scripts/prepare_data.py
```

数据字段与检查结果分别见 [数据字典](docs/DATA_DICTIONARY.md) 和 [输入检查](INPUT_AUDIT.md)，复现说明见 [REPRODUCTION.md](docs/REPRODUCTION.md)。

## 文档导航

完整分类见[文档索引](docs/README.md)，过往验收与旧版分析见[历史文档](docs/archive/README.md)。[历史源码包](releases/README.md)通过 GitHub Releases 提供 ZIP 与 SHA-256 校验文件。

| 文档 | 内容 |
| --- | --- |
| [项目任务](PROJECT_SPEC.md) | 数据背景与分析问题 |
| [四题分析](docs/ANALYSIS_STORY.md) | 通信、群体、化名和 Nadia 活动的分析结果与依据 |
| [当前分析快照](docs/CURRENT_ANALYSIS.md) | 可复核的统计与证据记录 |
| [可视化设计](docs/DESIGN_RATIONALE.md) | 任务组织、图形编码与交互设计 |
| [API 说明](docs/API.md) | 接口参数、返回结构与筛选约定 |
| [主题质量评审](docs/TOPIC_QUALITY_REVIEW.md) | 主题模型评估与代表原文核查 |
| [项目验收](docs/FINAL_PROJECT_AUDIT.md) | 实现记录、实际验证范围与待复核事项 |
