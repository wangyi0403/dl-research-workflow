# Design context and comparison

[English](COMPARISON.md) · [简体中文](COMPARISON_CN.md)

DL Research Workflow distills practical research-agent patterns into a portable
project contract: research question → evidence → experiment → result → manuscript.
Its key choices are inspectable in the actual files below.

| Design choice | Concrete implementation |
|---|---|
| Scientific judgment has an owner | Scope and authority in `00_start.md`; A–F decisions in their owning records |
| Questions precede model construction | Data audit, question candidates, feasibility, comparison and falsification in 01–05 |
| Results carry their lineage | Immutable experiment IDs, configuration hashes, source states and registry |
| Tables follow a declared run set | Result builder checks coverage, terminal states and metric provenance |
| Manuscripts follow the evidence | Claim/figure/section map in 09; figure and manuscript checks in 10–11 |
| Changes invalidate affected checks | Explicit A–F dependency routing, without restarting all unrelated work |
| Agents are replaceable | Shared file contracts, canonical skills, native Claude copies and generic explicit reading |
| Context is progressive | Current-stage entry in 00; relevant numbered records and selected profiles |

## Design influences and implementation

The tables group 27 projects by the research decisions they inform. Each row connects an upstream idea to a check, record or practice in the public workflow. The [distribution guide](ECOSYSTEM.md) identifies the material included with the 18 core skills.

### Questions and literature

| Design influence | Pattern considered | How this template organizes it |
|---|---|---|
| [ResearchStudio](https://github.com/microsoft/ResearchStudio/tree/main/ResearchStudio-Idea) | Decompose a novelty claim for targeted searches | Compare the closest work in [03](03_idea_report.md) and check substantive overlap against source passages. |
| [Research Literature Review](https://github.com/huangwb8/ChineseResearchLaTeX/tree/main/skills/research-literature-review) | End-to-end literature synthesis and related-work organization | Synthesis feeds the question/evidence map and checked manuscript claims |
| [AIPOCH Systematic Review](https://github.com/aipoch/medical-research-skills) | Structured search, screening and evidence appraisal | Study-specific inclusion rules and evidence strength; a generic workflow is not a certified medical review |
| [Medical Imaging Review](https://github.com/luwill/research-skills/tree/main/medical-imaging-review) | Domain-specific questions, methods and literature organization | Data audit and domain-specific evaluation protocols keep comparisons meaningful |
| [Research Superpower](https://github.com/kthorn/research-superpower) | Literature discovery, screening, citation tracing and synthesis | Search serves research gaps and claim decisions; original-source support enters the records |
| [meta-analysis-skill](https://github.com/O0000-code/meta-analysis-skill/tree/115ccdf19d06714b31627beba607f0f174b28225) | Calibrate extraction against human readings and compute pooled results with statistical scripts | Define extraction and pooling in [05](05_experiment_plan.md), trace inputs, conversions and the rerun command in [06](06_result_tables.md), and interpret discrepancies and pooled estimates in [08](08_analysis.md) |
| [K-Dense Scientific Agent Skills](https://github.com/K-Dense-AI/scientific-agent-skills) | Systematic literature workflows, citation checks and scientific visualization | Literature supports testable claims; figures trace to recorded runs and data without requiring the whole library |
| [Nature Skills](https://github.com/Yuan1z0825/nature-skills) | Structured literature processing, academic expression and figure workflows | Literature, claims, figures and manuscripts connect through shared stage records and checks |

### Research planning and execution

| Design influence | Pattern considered | How this template organizes it |
|---|---|---|
| [AI Scientist-v2](https://github.com/SakanaAI/AI-Scientist-v2) | Autonomous research and experimental iteration | Stage-based progress with budgets, stop rules and checked artifacts |
| [ScientistTwo](https://scientist-two.github.io/) · [Methods §§3.2–3.4](https://arxiv.org/html/2609.19644v1#S3.SS2) | Screen candidates on a subset and revise a method after ablation | Plan selection criteria in [05](05_experiment_plan.md), record which components to keep or change in [08](08_analysis.md), and update the adopted method in [04](04_methodology.md) |
| [Agent Laboratory](https://github.com/SamuelSchmidgall/AgentLaboratory) | Literature–experiment–report role collaboration | Handoffs carry question, claim and run IDs; the lead agent verifies integration |
| [AI-Researcher](https://github.com/HKUDS/AI-Researcher) | Connecting ideas, research execution and manuscripts | Persistent project records across stages, with replaceable tools and researcher decisions |
| [AI Research Skills](https://github.com/Orchestra-Research/AI-Research-SKILLs) | Reusable research skills and ideation lenses | 18 focused skills organized around Stage 0–6 and Gate A–F; question-quality references retain attribution |
| [POPPER](https://github.com/snap-stanford/POPPER) | Testable implications of a hypothesis | In [05](05_experiment_plan.md), choose a control that separates two predictions. Check that the control worked before interpreting the result. |
| [walkforward-guard](https://github.com/neeljshah/walkforward-guard) | Truncation checks on time-dependent features | Recompute features at selected cutoffs in [01](01_data_analysis.md). Verify label availability and preprocessing fit boundaries separately. |
| [Polaris](https://github.com/ZJU-REAL/Polaris) | Step verification and recovery | Reconcile the live job and recorded outputs before retrying in [07](07_experiment_tracker.md). A handoff preserves the repair count. |
| [rliable](https://github.com/google-research/rliable) | Uncertainty across runs and tasks | Choose the independent units and task weights in [05](05_experiment_plan.md). Show per-task effects alongside the aggregate in [08](08_analysis.md). |
| [PaperBench](https://github.com/openai/frontier-evals/tree/main/project/paperbench) | Separate implementation, execution and result matching | Set the tolerance in [05](05_experiment_plan.md). Record the outcome for each target tested from a separate copy in [12](12_release_readiness.md). |

### Writing, figures and revision

| Design influence | Pattern considered | How this template organizes it |
|---|---|---|
| [Academic Research Skills](https://github.com/Imbad0202/academic-research-skills) | Research–writing–review–revision loops | Review findings bind to manuscript versions; repairs recheck affected gates |
| [PaperOrchestra](https://github.com/Ar9av/PaperOrchestra) | Skill-based paper pipelines and quality assessment | Review perspectives follow the actual risk, with evidence and completed repairs as acceptance criteria |
| [Best-Paper-Writing-Skill](https://github.com/gulucaptain/Best-Paper-Writing-Skill) | Exemplars matched to the purpose of a passage | The paper plan records how an example builds its argument and which assumptions the current evidence supports. [09](09_paper_plan.md) · [paper-write](https://github.com/wangyi0403/dl-research-workflow/blob/main/.agents/skills/paper-write/references/paragraph-flow.md) |
| [PaperDraw](https://github.com/xzx34/PaperDraw) | Figure planning and proofing | Compare layouts with the scientific content held fixed and inspect the result at manuscript column width. [10](10_figure_report.md) · [FIGURE_STANDARD](FIGURE_STANDARD.md) |
| [Papilot](https://github.com/PapilotAI/papilot) | Revisions anchored to the rendered page | Trace comments to source locations and verify the revision against the rendered paper and response. [11](11_pre_submission_audit.md) · [paper-audit](https://github.com/wangyi0403/dl-research-workflow/blob/main/.agents/skills/paper-audit/references/AUDIT_GUIDE.md) |
| [paper-ai-detector](https://github.com/chengqing198-lang/paper-ai-detector) | Local changes in writing style | Use a shift in voice to guide rereading. Authorship is never inferred from a score. [11](11_pre_submission_audit.md) · [academic-humanizer](https://github.com/wangyi0403/dl-research-workflow/blob/main/.agents/skills/academic-humanizer/SKILL.md) |
| [Tavotto](https://github.com/Tavotto/Tavotto) | Multi-panel layouts and local edits | Inspect panels at print size and verify that styling preserves data and axis limits. [10](10_figure_report.md) · [FIGURE_STANDARD](FIGURE_STANDARD.md) |
| [AutoIllustrate](https://github.com/SakanaAI/AutoIllustrate) | Panel layout and visual inspection | Position labels after routing connectors. Inspect the editable slide and its export at publication width in [10](10_figure_report.md). |
| [TexAgentBench](https://github.com/xrh917/Texagent-aaai) | Preserve unrelated content during revisions | Trace related statements in [11](11_pre_submission_audit.md), screen the final engine log with `tex-log` and inspect adjacent pages when a float moves. |

### A concrete example

Literature discovery, screening and synthesis feed the question/evidence map in `03_idea_report.md`, comparisons and tests in `05_experiment_plan.md`, claim decisions in `08_analysis.md`, narrative locations in `09_paper_plan.md`, and citation checks in `11_pre_submission_audit.md`. Literature tools, experiment assistants and writing assistants share that persistent record chain.

Nature Skills' literature pipeline, K-Dense's review tools and this template can serve different layers of the work. Design influence does not automatically supply their scheduled delivery, every database, specialized medical procedures or complete tool collections.

[showyourwork](https://github.com/showyourwork/showyourwork) makes computed outputs manuscript dependencies. [Quarto Manuscript Template](https://github.com/Morrison-Lab/qmt/blob/main/index.qmd) embeds a named analysis output in the article. These patterns inform the optional CSV-to-LaTeX binding and freshness check. [CheckList](https://github.com/marcotcr/checklist) demonstrates task-specific known-answer, invariance and directional tests. Records 05 and 08 adapt that design to checks with scientifically justified expectations. These tools are not runtime dependencies.

For observational studies of policy or operational interventions, record 05 also links to the [AERS Python guide to empirical analysis](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills/tree/main/skills/00.1-Full-empirical-analysis-skill_Python) as an optional reference for choosing an econometric method suited to the estimand and available data.

## Sources and distribution scope

Design influence follows the maintainer's development account; upstream capabilities are grounded in the linked project documentation, and implementation descriptions in this repository's current files and tools. Claims of specific code/text adaptation still require material-level attribution and licenses: see [NOTICE](../NOTICE.md). See [sources and distribution scope](ECOSYSTEM.md) for the actual bundled boundary.

Several repositories contain a skill named Medical Imaging Review; the table identifies the reference used here. PaperOrchestra and Orchestra Research are different projects. These are design comparisons, not claims that other projects lack a capability or measured rankings of paper quality, acceptance rate, cost or speed.
