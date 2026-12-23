# DL Research Workflow

[English](README.md) · [简体中文](README_CN.md)

[![Latest release](https://img.shields.io/github/v/release/wangyi0403/dl-research-workflow?label=Latest)](https://github.com/wangyi0403/dl-research-workflow/releases/latest)
[![CI](https://github.com/wangyi0403/dl-research-workflow/actions/workflows/validate.yml/badge.svg?branch=main)](https://github.com/wangyi0403/dl-research-workflow/actions/workflows/validate.yml)
[![Core skills](https://img.shields.io/badge/core_skills-18-16a34a)](skills-catalog.json)
[![License](https://img.shields.io/badge/license-MIT-475569)](LICENSE)

**Trace a paper's claims back to the evidence.** Keep the protocol, recorded runs, result tables, figures and manuscript together in one research project. The researcher chooses the question, interprets the evidence and approves submission. The assistant organizes the work, runs checks and flags gaps.

**[Download v4.5.0 ZIP](https://github.com/wangyi0403/dl-research-workflow/archive/refs/tags/v4.5.0.zip)** · [Release notes](https://github.com/wangyi0403/dl-research-workflow/releases/tag/v4.5.0) · [Quick start](#start-here) · [Example](#example-from-two-sites-to-a-paper-claim) · [Workflow](docs/WORKFLOW_EN.md) · [Design influences](#design-influences)

## Start here

Use Python 3.10 or newer. Extract the ZIP or clone the repository, then open the directory containing `tools/project.py`. Setup uses only the Python standard library. For an existing study, see [how to adopt changes](SETUP.md#existing-studies).

The example works with a file-reading assistant. For Codex or Claude Code, replace both occurrences of `generic` with `codex` or `claude` respectively.

```bash
python tools/project.py init ../my-study --agent generic --profile full --dry-run
python tools/project.py init ../my-study --agent generic --profile full
python tools/project.py check ../my-study
```

The first command previews the files, the second creates a separate study alongside this directory, and the third checks the installation. The `full` profile includes 18 core skills. See [smaller profiles](SETUP.md#select-profiles) and [other assistants](SETUP.md#interface-details). The numbered records use Chinese headings. The [English index](docs/README_EN.md) explains each record.

**Open the new `my-study` directory and send this prompt to your assistant.**

```text
Read AGENTS.md, AI_START.md and docs/00_start.md. Respond in English.
Identify the current stage, available evidence and authorized scope.
For a new study, define the question, data boundaries, success criteria and budget.
Load only the relevant skills and records. Complete the next authorized step
and report the outputs, checks and unresolved questions.
```

## Example: From two sites to a paper claim

Does a fault warning model improve accuracy at both sites? The counts below are illustrative.

1. **Define the comparison.** Check what data and labels were available at each prediction time in [01](docs/01_data_analysis.md). In [05](docs/05_experiment_plan.md), fix the baseline, test period, metric and requirement that both sites improve.
2. **Trace the results.** Run the approved experiments and locate the configurations and outputs in the [registry](experiments/registry/experiments.csv). With 1,000 test cases per site, suppose correct predictions rise from 932 to 941 at A and stay at 932 at B.
3. **Write the finding.** At A, accuracy rose from 93.2% to 94.1%, a gain of 0.9 percentage points. At B, it stayed at 93.2%. The model did not meet the two-site criterion. Record the decision and its scope in [08](docs/08_analysis.md).
4. **Check the paper.** [Bind values to the result table](docs/WORKFLOW_EN.md#bound-manuscript-values), then review the abstract, captions and response letter. Match each value by site and model. Keep both baseline values and the result for B intact. [Review the final log and changed pages](docs/WORKFLOW_EN.md#review-a-revised-latex-manuscript).

## One evidence chain, seven stages

![Seven research stages and six scientific checks, from initial scope to the local submission package](resources/workflow-en.png)

| Stage | Work | Main records / checkpoint |
|---|---|---|
| 0 | Define scope, data access, budget and ownership | `docs/00_start.md` |
| 1 | Audit data; investigate literature; refine questions, methods and experiments | `docs/01`–`05`, Gates A/B |
| 2 | Execute recorded runs; analyze results and update claims | `experiments/registry`, `docs/06`–`08`, Gate C |
| 3 | Design the argument, figures and tables | `docs/09`–`10`, Gates D/E |
| 4 | Draft and check the manuscript against its evidence | `paper/`, `docs/11`, Gate F |
| 5 | Review and repair scientific or presentation issues | Versioned review findings and actual revisions |
| 6 | Prepare a reviewable submission/release package | `docs/12_release_readiness.md` |

The full numbered record filenames are listed in [the document index](docs/README_EN.md). A completed folder or successful script run is not a scientific gate pass.

### Follow a claim back to its evidence

![Evidence traceability: question, claim, run, results and manuscript](resources/evidence-chain-en.png)

The IDs are examples. Trace new experiments to runs and artifacts, historical results to their original sources and independent checks, and review claims to source passages and extraction records.

## One palette per paper

Keep a stable ID for each model so its color survives changes to legend order, panel layout and language. See the [palette example and commands](docs/WORKFLOW_EN.md#figure-and-revision-checks).

## Design influences

The 27 projects in the [comparison](docs/COMPARISON.md) informed this workflow. The examples below connect each idea to a decision researchers make in their own projects.

| Research task | Selected projects | How the workflow uses the idea |
|---|---|---|
| Research questions | [AI Scientist-v2](https://github.com/SakanaAI/AI-Scientist-v2), [ResearchStudio](https://github.com/microsoft/ResearchStudio/tree/main/ResearchStudio-Idea), [POPPER](https://github.com/snap-stanford/POPPER) | Identify a rival explanation and design a control that separates the predictions. |
| Literature and evidence | [K-Dense Scientific Agent Skills](https://github.com/K-Dense-AI/scientific-agent-skills), [Nature Skills](https://github.com/Yuan1z0825/nature-skills), [meta-analysis-skill](https://github.com/O0000-code/meta-analysis-skill/tree/115ccdf19d06714b31627beba607f0f174b28225) | Trace claims to source passages and recompute pooled estimates. |
| Data and experiments | [walkforward-guard](https://github.com/neeljshah/walkforward-guard), [Polaris](https://github.com/ZJU-REAL/Polaris), [CheckList](https://github.com/marcotcr/checklist) | Replay features at the prediction cutoff and reconcile interrupted jobs before retrying. |
| Results and replication | [rliable](https://github.com/google-research/rliable), [PaperBench](https://github.com/openai/frontier-evals/tree/main/project/paperbench), [showyourwork](https://github.com/showyourwork/showyourwork) | Report per-task differences and compare independently reproduced values with preset tolerances. |
| Writing and figures | [Best-Paper-Writing-Skill](https://github.com/gulucaptain/Best-Paper-Writing-Skill), [PaperDraw](https://github.com/xzx34/PaperDraw), [AutoIllustrate](https://github.com/SakanaAI/AutoIllustrate) | Plan paragraphs around the argument and inspect connectors and labels at publication width. |
| Revision and delivery | [TexAgentBench](https://github.com/xrh917/Texagent-aaai), [Papilot](https://github.com/PapilotAI/papilot), [Tavotto](https://github.com/Tavotto/Tavotto) | Follow changes across files and check the final log, affected pages and reviewer replies. |

Setup installs the selected [core skills](docs/ECOSYSTEM.md) from this repository. It does not install the projects listed above. [NOTICE](NOTICE.md) covers the adapted materials distributed here.

## What's included

<details>
<summary>View the directory layout</summary>

```text
.
├── AGENTS.md / CLAUDE.md / AI_START.md  # Shared rules and assistant entry points
├── skill-manifest.json                 # Version, profiles and support dependencies
├── .agents/skills/                     # 18 core skills with references and scripts
├── .agenthub/runtime/                  # Paper-audit support; not an extra skill
├── docs/                              # 00–12 records, workflow and writing guidance
├── figures.pptx                       # Editable layout pages for multi-panel figures
├── data/                              # Research inputs, README.md and prepare.py
├── literature/                        # Reference originals and provenance, local by default
├── experiments/                       # Configurations, source, runner contracts and registry
├── results/                           # Traceable structured outputs, figures and tables
├── paper/                             # Manuscripts and local submission materials
├── tmp/                               # Temporary files created as needed
├── resources/                         # Workflow/organization figures and editable sources
├── licenses/                          # Licenses for bundled material
└── tools/                             # Portable initializer, checks and regression tests
```

</details>

## Practical boundaries

Keep [data preparation](data/README.md) beside the inputs. Implement training and evaluation in `experiments/src/` and call them from `experiments/scripts/`. Look up each run in `experiments/registry/experiments.csv`. Use [figures.pptx](figures.pptx) for layouts. Save `comparison.py` and `comparison.pdf` side by side in [results/figures/](results/figures/README.md). Prefix diagnostic filenames with the run ID.

Keep source papers directly in `literature/` for one manuscript. With multiple manuscripts use `literature/<paper-id>/` and select individual shared files explicitly from `literature/_shared/`. Track evidence by manuscript in 03 and keep citation databases with the manuscript in `paper/`.

Adapters supply files and instructions; they do not guarantee every assistant's tool execution, scheduling or native skill discovery. Actual capabilities depend on your selected agent. Optional plotting/audit features list their own dependencies, and missing checks remain explicit rather than passed. No credentials, research data or global MCP configuration are bundled.

Researcher approval is required for external publication, paid compute, data sharing and final scientific claims. Configure those boundaries in `docs/00_start.md`.

MIT for this project's material; preserve the third-party notices in [NOTICE.md](NOTICE.md) and `licenses/`.
