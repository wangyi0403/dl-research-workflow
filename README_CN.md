# DL Research Workflow 4.5

**从研究问题，到证据可追溯的论文。**

[English](README.md) | [简体中文](README_CN.md)

[快速开始](#快速开始) · [科研配色](#同一篇论文系列颜色保持一致) · [完整流程](docs/WORKFLOW.md) · [设计借鉴](#设计借鉴) · [项目对照](docs/COMPARISON_CN.md)

![版本](https://img.shields.io/badge/version-4.5.0-2563eb)
![核心技能](https://img.shields.io/badge/core_skills-18-16a34a)
![Agent入口](https://img.shields.io/badge/agents-Codex_%7C_Claude_Code_%7C_generic-7c3aed)
![许可](https://img.shields.io/badge/license-MIT-475569)

把一次实验的输入、运行记录、结果和图表连到稿件中的具体论断。研究者决定研究问题、核实证据解释并确认投稿，助手按需执行各阶段的检查。

![从研究范围到本地投稿包的七个阶段，标明六个科学检查点](resources/workflow-cn.png)

**一次实验更新，哪些地方要跟着改？** 假设甲站准确率从 93.2% 改为 94.1%，乙站仍为 93.2%。用[数值绑定](docs/06_result_tables.md#从结果表引用稿件数值)更新甲站的引用，再复核摘要、图注和回复信中的手动填写的数字与提升幅度。甲站提高了 0.9 个百分点，乙站的同值记录应保留。[返修检查](docs/11_pre_submission_audit.md)可帮助定位变化页和末轮编译仍未解决的引用。

## 这套模板解决什么问题？

- **论断与证据接得上。** 每项研究判断关联实验、结果表、图、引用与稿件位置。
- **实验过程找得回。** 不可变运行身份、配置、日志与终态进入统一台账；按预先约定的运行集合生成结果表。
- **审查能推动修复。** 程序检查、科学审阅与作者决定分别记录；变化后只重新检查受影响的 Gate。
- **复用已有助手。** 使用通用 `AGENTS.md`、Claude Code 入口及显式启动提示，技能和支持脚本保存在项目内。
- **按阶段加载能力。** 可分别选择研究、写作、绘图和发布准备，不需要先装一套全局工具市场。
- **研究者掌握方向。** 科学问题、证据解释、稿件和发布决定由研究者负责；AI 辅助执行，不承担科学签认。

## 快速开始

下载或克隆本仓库，使用 Python 3.10+。**从发布仓库目录**执行以下命令，在仓库之外创建独立研究项目；初始化仅依赖标准库。

```bash
python tools/project.py init ../my-study --agent generic --profile full --dry-run
python tools/project.py init ../my-study --agent generic --profile full
python tools/project.py check ../my-study
```

按所用助手替换 `--agent` 的值：

| 助手 | 参数值 | 打开 `my-study` 后使用 |
|---|---|---|
| Codex | `codex` | `AGENTS.md` 与项目 `.agents/skills/` |
| Claude Code | `claude` | `CLAUDE.md` 与生成的 `.claude/skills/` 副本 |
| DeepSeek Harness | `dsh` | 显式提供 `AI_START.md` 与当前技能文件 |
| ZCode | `zcode` | 工作区 `AGENTS.md`；显式读技能或选择项目级导入 |
| 其他可读项目文件的助手 | `generic` | 下方启动提示词，显式读取项目文件 |

**打开新项目后，直接把这段话发给助手：**

```text
读取当前工作区的 AGENTS.md、AI_START.md 和 docs/00_start.md。
使用简体中文交流；论文语言按本项目约定。
先确认当前阶段、已有证据和缺失的关键决定。
新项目先帮我明确研究问题、数据边界、成功标准和预算。
只加载当前阶段与相关技能；在已约定范围内提出并完成下一项有用工作。
报告实际产物与核验结果，不把缺失检查当作通过。
```

上面的命令将 18 项核心技能全部放入新项目，助手按阶段读取。如果只需研究阶段的技能，初始化时可选 `--profile research`，后续再从完整发布仓库运行 `python tools/project.py add ../my-study --profile writing figures`。

[分组、已有项目保护及依赖说明](SETUP_CN.md) · [兼容边界与官方依据](docs/AGENT_COMPATIBILITY.md)。适配器提供文件入口，原生技能发现和实际工具调用取决于宿主。

## 七个阶段，一条证据链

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

图中 ID 为结构示例。实际论断必须关联本项目真实运行和产物；建立链接本身不代表科学结论成立。

## 同一篇论文，系列颜色保持一致

新稿优先根据主要图型和单图最多并列的系列数选一套配色。图中三个例子使用不同的稿件 ID 和合成数据。

![两条曲线选 Xiaomi，三组柱形选 Google，五条曲线选 Microsoft](resources/palette-demo.png)

折线或分类散点图按 1–2、3–4、5 组以上分别选 Xiaomi、Google、Microsoft。柱状图、箱线图和分类示意图在 3 组以内选 Google，4 组起选 Microsoft。超过 6 组优先分面，连续数值保留合适的科学色阶。作者已确认的颜色和期刊要求优先。

从安装了绘图技能的项目根目录运行，或让助手按 [09 图表计划](docs/09_paper_plan.md) 执行。

```bash
python .agents/skills/scientific-figure-making/scripts/paper_palette.py --paper main --kind line --max-series 3 Model Baseline Control
```

这条命令把系列映射写入 `resources/palette-main.json`，加 `--preview` 可只看建议。后续按 ID 取色，即使图例换序、只画部分系列或改为柱状图，原来的颜色也不变。多篇论文使用不同的 `--paper`。绘图代码需读取映射，已有图稿保持原样。详见[绘图规范](docs/FIGURE_STANDARD.md#同稿配色)。

## 设计借鉴

这套模板借鉴了 20 多个科研与写作项目。下表按研究者需要做的决定列出代表来源。每项做法都落在已有的项目记录或检查工具里。

| 科研环节 | 代表项目 | 在本模板中的用法 |
|---|---|---|
| 研究构思 | [AI Scientist-v2](https://github.com/SakanaAI/AI-Scientist-v2)、[ResearchStudio](https://github.com/microsoft/ResearchStudio/tree/main/ResearchStudio-Idea)、[POPPER](https://github.com/snap-stanford/POPPER) | 找出最强替代解释，设计预测结果不同的对照。 |
| 文献与证据 | [K-Dense Scientific Agent Skills](https://github.com/K-Dense-AI/scientific-agent-skills)、[Nature Skills](https://github.com/Yuan1z0825/nature-skills)、[meta-analysis-skill](https://github.com/O0000-code/meta-analysis-skill/tree/115ccdf19d06714b31627beba607f0f174b28225) | 把论断连到原文位置，复算综合结果。 |
| 数据与实验 | [walkforward-guard](https://github.com/neeljshah/walkforward-guard)、[Polaris](https://github.com/ZJU-REAL/Polaris)、[CheckList](https://github.com/marcotcr/checklist) | 按可用时刻重算特征，核对中断作业后再决定是否重跑。 |
| 结果与复现 | [rliable](https://github.com/google-research/rliable)、[PaperBench](https://github.com/openai/frontier-evals/tree/main/project/paperbench)、[showyourwork](https://github.com/showyourwork/showyourwork) | 列出各任务差异，检查独立复算值是否落在预定容差内。 |
| 写作与配图 | [Best-Paper-Writing-Skill](https://github.com/gulucaptain/Best-Paper-Writing-Skill)、[PaperDraw](https://github.com/xzx34/PaperDraw)、[AutoIllustrate](https://github.com/SakanaAI/AutoIllustrate) | 按论证需要组织段落，在稿件实际栏宽检查图中连线和标签。 |
| 返修与交付 | [TexAgentBench](https://github.com/xrh917/Texagent-aaai)、[Papilot](https://github.com/PapilotAI/papilot)、[Tavotto](https://github.com/Tavotto/Tavotto) | 追踪跨文件修改，复查末轮日志、变化页与审稿回复。 |

[完整项目对照](docs/COMPARISON_CN.md)列出更多来源和具体用法。公开版提供 [18 个核心技能](docs/ECOSYSTEM_CN.md)，初始化时不会自动安装表中的项目。随包改编材料的归属与许可见 [NOTICE](NOTICE.md)。

## 仓库内容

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

## 使用边界

[数据准备](data/README.md) 与数据放在一起。训练、评估实现位于 `experiments/src/`，启动与汇总入口位于 `experiments/scripts/`。从 `experiments/registry/experiments.csv` 定位 `results/logs/<实验ID>/`。在根目录 [figures.pptx](figures.pptx) 拼图，[results/figures/](results/figures/README.md) 直接存放 `comparison.py`、`comparison.pdf` 等同名源文件与导出。

单篇论文将原文直接放在 `literature/`。多篇共用项目时，按 [00](docs/00_start.md) 选择 `literature/<稿件ID>/`。明确引用的共用原文可放 `literature/_shared/`，每篇的证据判断分别记在 [03](docs/03_idea_report.md)。

适配器提供目录和读取入口，各助手的工具调用、监督调度及原生技能发现需要在实际环境中核验。绘图或稿件审计的可选依赖按功能安装；缺失检查明确记录，不能当作通过。本仓库不包含凭据、实际研究数据或全局 MCP 配置。

外部发布、付费计算、数据共享和最终科学结论需要研究者确认；项目边界写入 `docs/00_start.md`。项目材料采用 MIT，第三方来源及许可保留在 [NOTICE.md](NOTICE.md) 与 `licenses/`。
