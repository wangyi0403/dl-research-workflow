# DL Research Workflow

[English](README.md) · [简体中文](README_CN.md)

[![Latest release](https://img.shields.io/github/v/release/wangyi0403/dl-research-workflow?label=Latest)](https://github.com/wangyi0403/dl-research-workflow/releases/latest)
[![CI](https://github.com/wangyi0403/dl-research-workflow/actions/workflows/validate.yml/badge.svg?branch=main)](https://github.com/wangyi0403/dl-research-workflow/actions/workflows/validate.yml)
[![Core skills](https://img.shields.io/badge/core_skills-18-16a34a)](skills-catalog.json)
[![License](https://img.shields.io/badge/license-MIT-475569)](LICENSE)

**从研究问题到论文，追溯每项结论的依据。** 这套模板把实验协议、运行记录、结果表、图和论文放进同一个项目。研究者决定研究问题、解释证据和批准投稿，助手按阶段整理材料、执行检查并报告缺口。

**[下载 v4.5.0 ZIP](https://github.com/wangyi0403/dl-research-workflow/archive/refs/tags/v4.5.0.zip)** · [发布说明](https://github.com/wangyi0403/dl-research-workflow/releases/tag/v4.5.0) · [快速开始](#快速开始) · [示例](#示例从两站数据到论文结论) · [完整流程](docs/WORKFLOW.md) · [设计借鉴](#设计借鉴)

## 快速开始

使用 Python 3.10 或更高版本。解压 ZIP 或克隆仓库，进入包含 `tools/project.py` 的目录。初始化仅需 Python 标准库。已有研究项目请先看[升级说明](SETUP_CN.md#已有科研项目)。

默认示例适用于能读取项目文件的助手。使用 Codex 时把两处 `generic` 都改为 `codex`，使用 Claude Code 时都改为 `claude`。

```bash
python tools/project.py init ../my-study --agent generic --profile full --dry-run
python tools/project.py init ../my-study --agent generic --profile full
python tools/project.py check ../my-study
```

第一条命令只预览，第二条在相邻目录创建独立项目，第三条核对安装。`full` 包含 18 个核心技能。只做研究或写作时，可[按阶段安装](SETUP_CN.md#按阶段选择)。其他入口见[助手适配说明](SETUP_CN.md#助手入口细节)。

**打开新建的 `my-study`，把这段话发给助手。**

```text
读取 AGENTS.md、AI_START.md 和 docs/00_start.md，用简体中文沟通。
先核对当前阶段、已有证据和授权。新项目先确定问题、数据边界、成功判据和预算。
只读取本阶段需要的技能和记录。在授权范围内完成下一步，说明产物、核验结果和待解决的问题。
```

## 示例：从两站数据到论文结论

假设要检验一种故障预警模型能否同时提高两个站点的准确率。以下数字为演示数据。

1. **先定比较条件。** 在 [01](docs/01_data_analysis.md) 核对每个预测时刻能看到的数据和标签。在 [05](docs/05_experiment_plan.md) 固定基线、测试时段、指标和两站分别改善的判据。
2. **追溯每个结果。** 经批准后执行实验，从[实验台账](experiments/registry/experiments.csv)定位配置和输出。假设每站有 1,000 个测试样本，甲站正确数从 932 增至 941，乙站保持 932。
3. **写出证据支持的结论。** 甲站准确率从 93.2% 提高至 94.1%，增加 0.9 个百分点，乙站维持 93.2%。两站并未同时改善。在 [08](docs/08_analysis.md) 记录这一判断和适用范围。
4. **核对成稿。** [绑定结果表中的数值](docs/06_result_tables.md#从结果表引用稿件数值)，复核摘要、图注和回复信。按站点和模型区分同值记录，保留两站的基线和乙站的结果。[投稿前审计](docs/11_pre_submission_audit.md#latex-成稿核验)说明如何检查末轮日志和变化页。

## 七个阶段，一条证据链

![从研究范围到本地投稿包的七个阶段，标明六个科学检查点](resources/workflow-cn.png)

| 阶段 | 工作 | 主要记录 / 检查点 |
|---|---|---|
| 0 | 定义范围、数据访问、预算和决策边界 | `docs/00_start.md` |
| 1 | 数据审计、文献与选题、方法和实验设计 | `docs/01`–`05`，Gate A/B |
| 2 | 执行实验、分析结果、更新论断 | 实验台账、`docs/06`–`08`，Gate C |
| 3 | 组织论文论证、图与表 | `docs/09`–`10`，Gate D/E |
| 4 | 基于证据写作与核验稿件 | `paper/`、`docs/11`，Gate F |
| 5 | 科学审阅与实际修复 | 带版本的审查问题和修订记录 |
| 6 | 准备可审阅的投稿 / 发布包 | `docs/12_release_readiness.md` |

完整记录位置见 [文档索引](docs/README.md)。目录齐全、脚本运行成功和科学 Gate 通过是不同的完成条件。

### 从论文论断追溯实际证据

![研究问题、论断、运行、结果与稿件之间的证据链](resources/evidence-chain-cn.png)

图中 ID 为示例。新实验追溯到运行记录和产物，历史结果核对原始来源与复算范围，综述结论关联原文位置及提取记录。

## 同一篇论文，系列颜色保持一致

为每个系列分配稳定的 ID，让同一模型在图例换序、分面或翻译后仍使用相同颜色。参见[配色示例和命令](docs/FIGURE_STANDARD.md#同稿配色)。

## 设计借鉴

这套模板借鉴了 27 个科研与写作项目。下表按研究者需要做的决定列出代表来源。每项做法都落在已有的项目记录或检查工具里。

| 科研环节 | 代表项目 | 在本模板中的用法 |
|---|---|---|
| 研究构思 | [AI Scientist-v2](https://github.com/SakanaAI/AI-Scientist-v2)、[ResearchStudio](https://github.com/microsoft/ResearchStudio/tree/main/ResearchStudio-Idea)、[POPPER](https://github.com/snap-stanford/POPPER) | 找出最强替代解释，设计预测结果不同的对照。 |
| 文献与证据 | [K-Dense Scientific Agent Skills](https://github.com/K-Dense-AI/scientific-agent-skills)、[Nature Skills](https://github.com/Yuan1z0825/nature-skills)、[meta-analysis-skill](https://github.com/O0000-code/meta-analysis-skill/tree/115ccdf19d06714b31627beba607f0f174b28225) | 把论断连到原文位置，复算综合结果。 |
| 数据与实验 | [walkforward-guard](https://github.com/neeljshah/walkforward-guard)、[Polaris](https://github.com/ZJU-REAL/Polaris)、[CheckList](https://github.com/marcotcr/checklist) | 按可用时刻重算特征，核对中断作业后再决定是否重跑。 |
| 结果与复现 | [rliable](https://github.com/google-research/rliable)、[PaperBench](https://github.com/openai/frontier-evals/tree/main/project/paperbench)、[showyourwork](https://github.com/showyourwork/showyourwork) | 列出各任务差异，检查独立复算值是否落在预定容差内。 |
| 写作与配图 | [Best-Paper-Writing-Skill](https://github.com/gulucaptain/Best-Paper-Writing-Skill)、[PaperDraw](https://github.com/xzx34/PaperDraw)、[AutoIllustrate](https://github.com/SakanaAI/AutoIllustrate) | 按论证需要组织段落，在稿件实际栏宽检查图中连线和标签。 |
| 返修与交付 | [TexAgentBench](https://github.com/xrh917/Texagent-aaai)、[Papilot](https://github.com/PapilotAI/papilot)、[Tavotto](https://github.com/Tavotto/Tavotto) | 追踪跨文件修改，复查末轮日志、变化页与审稿回复。 |

[完整项目对照](docs/COMPARISON_CN.md)列出更多来源和具体用法。公开版提供 [18 个核心技能](skills-catalog.json)，初始化时不会自动安装表中的项目。[收录范围](docs/ECOSYSTEM_CN.md)列出随包材料，归属与许可见 [NOTICE](NOTICE.md)。

## 仓库内容

<details>
<summary>查看目录和文件用途</summary>

```text
.
├── AGENTS.md / CLAUDE.md / AI_START.md  # 通用规则与助手入口
├── skill-manifest.json                 # 版本、profile与运行支持
├── .agents/skills/                     # 18个核心技能、参考与脚本
├── .agenthub/runtime/                  # 稿件审计支持，不计为额外技能
├── docs/                              # 00–12记录、流程与写作规范
├── figures.pptx                       # 可编辑的拼图工作文件
├── data/                              # 研究数据、README.md 和预处理程序 prepare.py
├── literature/                        # 参考文献原文及来源，默认不提交
├── experiments/                       # 配置、实现、运行契约与台账
├── results/                           # 读数、汇总表、图和按实验编号保存的日志
├── paper/                             # 稿件、引文库、回复信与本地投稿材料
├── tmp/                               # 按需创建的临时文件与缓存
├── resources/                         # 流程、目录图与可编辑源文件
├── licenses/                          # 随包材料的许可文件
└── tools/                             # 可移植初始化、检查与回归验证
```

</details>

## 使用边界

[数据准备](data/README.md) 与数据放在一起。训练、评估实现位于 `experiments/src/`，启动与汇总入口位于 `experiments/scripts/`。从 `experiments/registry/experiments.csv` 定位 `results/logs/<实验ID>/`。在根目录 [figures.pptx](figures.pptx) 拼图，[results/figures/](results/figures/README.md) 直接存放 `comparison.py`、`comparison.pdf` 等同名源文件与导出。

单篇论文将原文直接放在 `literature/`。多篇共用项目时，按 [00](docs/00_start.md) 选择 `literature/<稿件ID>/`。明确引用的共用原文可放 `literature/_shared/`，每篇的证据判断分别记在 [03](docs/03_idea_report.md)。

适配器提供目录和读取入口，各助手的工具调用、监督调度及原生技能发现需要在实际环境中核验。绘图或稿件审计的可选依赖按功能安装；缺失检查明确记录，不能当作通过。本仓库不包含凭据、实际研究数据或全局 MCP 配置。

外部发布、付费计算、数据共享和最终科学结论需要研究者确认；项目边界写入 `docs/00_start.md`。项目材料采用 MIT，第三方来源及许可保留在 [NOTICE.md](NOTICE.md) 与 `licenses/`。
