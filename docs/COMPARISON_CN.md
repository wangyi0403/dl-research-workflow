# 设计背景与对比

[English](COMPARISON.md) · [简体中文](COMPARISON_CN.md)

本模板把科研 Agent 的实践思路组织为可移植的项目契约：研究问题、证据、实验、结果和稿件能够逐项对应。区别体现在实际结构和执行要求中。

| 设计选择 | 具体落实 |
|---|---|
| 科学判断有负责人 | 00记录范围与权限；A–F结论写入对应阶段记录 |
| 先恢复科学问题，再构建方法 | 01–05记录数据、问题候选、可行性、比较对象与证伪条件 |
| 结果保留完整来源链 | 不可变运行身份、配置哈希、原始状态和统一台账 |
| 结果表按预先约定的集合生成 | 表构建器核验运行覆盖、终态、指标及数值来源 |
| 稿件围绕证据组织 | 09追踪论断/图表/章节，10–11核验图表和稿件 |
| 变化只使相关检查失效 | A–F有明确依赖路由，保留未受影响的判断 |
| 助手可以替换 | 通用文件契约、规范技能目录、Claude副本与显式读取入口 |
| 上下文按需展开 | 00当前状态、阶段文档和能力profile分层读取 |

## 设计借鉴与本模板的实现

下表按科研任务列出 27 个参考项目，逐项说明借鉴了什么、在哪个环节使用。公开版 18 个核心技能的材料来源见[收录范围](ECOSYSTEM_CN.md)。

### 选题与文献

| 设计借鉴来源 | 借鉴的侧重 | 在本模板中的组织方式与区别 |
|---|---|---|
| [ResearchStudio](https://github.com/microsoft/ResearchStudio/tree/main/ResearchStudio-Idea) | 将创新点拆成可检索的问题、机制与适用条件 | [03](03_idea_report.md) 比较最接近的工作，回到原文区分实质重合和名称相似。 |
| [Research Literature Review](https://github.com/huangwb8/ChineseResearchLaTeX/tree/main/skills/research-literature-review) | 全流程文献综合与相关工作组织 | 文献综合进入问题和证据图，保持引用核验与正文论断一致 |
| [AIPOCH Systematic Review](https://github.com/aipoch/medical-research-skills) | 检索、筛选与证据质量评价的规范化 | 按研究类型明确纳入规则与证据强度；通用流程不等同医学系统综述认证 |
| [Medical Imaging Review](https://github.com/luwill/research-skills/tree/main/medical-imaging-review) | 面向具体领域的问题、方法与文献组织 | 以数据审计和领域评价协议承接专项知识，保护比较公平性 |
| [Research Superpower](https://github.com/kthorn/research-superpower) | 文献发现、筛选、引文追踪与综合 | 检索服务于研究缺口与论断判断；原文支持和来源标识进入记录 |
| [meta-analysis-skill](https://github.com/O0000-code/meta-analysis-skill/tree/115ccdf19d06714b31627beba607f0f174b28225) | 用人工参照校准提取字段，用脚本执行统计合并 | [05](05_experiment_plan.md) 约定提取与合并方法，[06](06_result_tables.md) 保留原文位置、换算与复算命令，[08](08_analysis.md) 解释复核分歧及合并结果 |
| [K-Dense Scientific Agent Skills](https://github.com/K-Dense-AI/scientific-agent-skills) | 系统文献流程、引文核验与科学可视化 | 文献服务于可检验论断，图表关联真实运行和数据；不要求装完整技能库 |
| [Nature Skills](https://github.com/Yuan1z0825/nature-skills) | 结构化文献处理、学术表达与科研绘图流程 | 把文献、论断、图表和稿件接入统一阶段记录与核验规则 |

### 研究组织与实验

| 设计借鉴来源 | 借鉴的侧重 | 在本模板中的组织方式与区别 |
|---|---|---|
| [AI Scientist-v2](https://github.com/SakanaAI/AI-Scientist-v2) | 自主研究与实验迭代 | 把探索推进落实为有预算、停止条件与产物核验的阶段流程 |
| [ScientistTwo](https://scientist-two.github.io/) · [方法 §3.2–3.4](https://arxiv.org/html/2609.19644v1#S3.SS2) | 小样本筛选、消融驱动的方法修订 | [05](05_experiment_plan.md) 预定筛选与选版判据，[08](08_analysis.md) 记录部件取舍，采用的版本写回 [04](04_methodology.md) |
| [Agent Laboratory](https://github.com/SamuelSchmidgall/AgentLaboratory) | 文献—实验—报告的角色协作 | 交接携带问题、论断和运行 ID，主控核验后整合 |
| [AI-Researcher](https://github.com/HKUDS/AI-Researcher) | 连接选题、研究执行与论文的端到端流程 | 用项目内记录接续全流程，保留工具替换和研究者决定 |
| [AI Research Skills](https://github.com/Orchestra-Research/AI-Research-SKILLs) | 可复用科研技能与研究构思视角 | 围绕 Stage 0–6、Gate A–F 组织18项核心；问题质量参考保留来源 |
| [POPPER](https://github.com/snap-stanford/POPPER) | 把假设转化为可检验预测 | 在 [05](05_experiment_plan.md) 选择能区分两种解释的对照，确认对照本身有效后再判断机制。 |
| [walkforward-guard](https://github.com/neeljshah/walkforward-guard) | 时序特征截断检查 | 在 [01](01_data_analysis.md) 选取截点重算特征，另查标签可用时刻与预处理拟合范围。 |
| [Polaris](https://github.com/ZJU-REAL/Polaris) | 分步验收与中断恢复 | 在 [07](07_experiment_tracker.md) 对照实际作业和产物决定是否重试，交接保留累计修复次数。 |
| [rliable](https://github.com/google-research/rliable) | 多次运行和跨任务汇总的不确定性 | 在 [05](05_experiment_plan.md) 明确独立单位与任务权重，在 [08](08_analysis.md) 并列各任务差值和总体估计。 |
| [PaperBench](https://github.com/openai/frontier-evals/tree/main/project/paperbench) | 区分实现、执行和结果匹配 | 在 [05](05_experiment_plan.md) 预定容差，在 [12](12_release_readiness.md) 逐项记录独立副本的复算结果。 |

### 写作、图表与返修

| 设计借鉴来源 | 借鉴的侧重 | 在本模板中的组织方式与区别 |
|---|---|---|
| [Academic Research Skills](https://github.com/Imbad0202/academic-research-skills) | 研究—写作—审阅—修订的闭环 | 审阅结论绑定稿件版本，修复后重验受影响的 Gate |
| [PaperOrchestra](https://github.com/Ar9av/PaperOrchestra) | 技能驱动的论文流水线与质量评估 | 按具体风险选择审阅视角，以实际证据和修订闭环验收 |
| [Best-Paper-Writing-Skill](https://github.com/gulucaptain/Best-Paper-Writing-Skill) | 按论证任务选择范例 | 在 09 记录要借鉴的推理步骤与前提，用本研究的证据决定措辞 [09](09_paper_plan.md) · [paper-write](https://github.com/wangyi0403/dl-research-workflow/blob/main/.agents/skills/paper-write/references/paragraph-flow.md) |
| [PaperDraw](https://github.com/xzx34/PaperDraw) | 构图、校对与入稿 | 用相同科学内容比较构图，在论文实际栏宽下复核 [10](10_figure_report.md) · [FIGURE_STANDARD](FIGURE_STANDARD.md) |
| [Papilot](https://github.com/PapilotAI/papilot) | 从排版页定位修订 | 把问题关联到原稿位置，修改后复核成稿与回复 [11](11_pre_submission_audit.md) · [paper-audit](https://github.com/wangyi0403/dl-research-workflow/blob/main/.agents/skills/paper-audit/references/AUDIT_GUIDE.md) |
| [paper-ai-detector](https://github.com/chengqing198-lang/paper-ai-detector) | 定位段落风格变化 | 将语气突变的段落交给作者复核，不凭评分判断作者身份 [11](11_pre_submission_audit.md) · [academic-humanizer](https://github.com/wangyi0403/dl-research-workflow/blob/main/.agents/skills/academic-humanizer/SKILL.md) |
| [Tavotto](https://github.com/Tavotto/Tavotto) | 多面板排版与局部编辑 | 按最终尺寸检查面板和图例，单独核对样式调整前后的数据与坐标范围 [10](10_figure_report.md) · [FIGURE_STANDARD](FIGURE_STANDARD.md) |
| [AutoIllustrate](https://github.com/SakanaAI/AutoIllustrate) | 面板布局与视觉检查 | 先布置连线再定位标签，在 [10](10_figure_report.md) 核对原生幻灯片及最终栏宽下的成图。 |
| [TexAgentBench](https://github.com/xrh917/Texagent-aaai) | 联动修改与无关内容保护 | 在 [11](11_pre_submission_audit.md) 联查同一事实，用 `tex-log` 筛查末轮日志，浮动体移动后复核相邻页。 |

### 一个具体例子

采用文献流程的检索、筛选和综合经验后，相关工作不止成为一份读书报告：它进入 `03_idea_report.md` 的问题与证据图，支持 `05_experiment_plan.md` 的比较和检验，再关联 `08_analysis.md` 的论断处置、`09_paper_plan.md` 的叙事位置及 `11_pre_submission_audit.md` 的引文核验。文献技能、实验助手和写作助手由这条共同记录链接续。

Nature Skills 的文献流水线、K-Dense 的文献综述工具和本模板可承担不同层次的工作。设计借鉴不表示本模板自动拥有它们的定时推送、所有数据库、专项医学流程或完整工具集合。

[showyourwork](https://github.com/showyourwork/showyourwork) 将计算产物作为稿件依赖，[Quarto 稿件示例](https://github.com/Morrison-Lab/qmt/blob/main/index.qmd) 在正文引用具名分析结果。模板借鉴这两种做法实现 CSV 到 LaTeX 的数值绑定与过期检查。[CheckList](https://github.com/marcotcr/checklist) 的已知答案、不变性和方向性测试用于启发 05/08 的条件性评价设计。

在涉及政策或运营干预的观察性研究中，05 还列出可按需查阅的 [AERS Python 实证指南](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills/tree/main/skills/00.1-Full-empirical-analysis-skill_Python)，用于选择与目标效应和数据结构相符的计量方法。

## 来源与收录范围

设计借鉴依据维护者的开发说明；上游功能依据链接中的项目文档，本模板的实现依据当前文件和工具。逐项代码或文字改编的声明仍须对应具体材料与许可，见 [NOTICE](../NOTICE.md)；实际随包范围见[来源与收录范围](ECOSYSTEM_CN.md)。

Medical Imaging Review 在多个仓库中存在同名技能，表中链接明确指定本次对比对象；PaperOrchestra 与 Orchestra Research 是不同项目。比较说明设计侧重，不代表其他项目缺少某种能力，也不宣称论文质量、录用率、成本或速度优势。
