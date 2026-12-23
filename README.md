# DL Research Workflow 4.5

**From a research question to an auditable paper.**

[English](README.md) | [简体中文](README_CN.md)

[Quick start](#start-here) · [Figure palettes](#one-palette-per-paper) · [Workflow](docs/WORKFLOW_EN.md) · [Design influences](#design-influences) · [Project comparison](docs/COMPARISON.md)

![Version](https://img.shields.io/badge/version-4.5.0-2563eb)
![Core skills](https://img.shields.io/badge/core_skills-18-16a34a)
![Agent interfaces](https://img.shields.io/badge/agents-Codex_%7C_Claude_Code_%7C_generic-7c3aed)
![License](https://img.shields.io/badge/license-MIT-475569)

Trace a claim in a manuscript back to the figure, results, recorded runs and inputs that support it. Researchers decide the question, interpret the evidence and approve submission. Assistants carry out the checks needed at each stage.

![Seven research stages and six scientific checks, from initial scope to the local submission package](resources/workflow-en.png)

**Which claims change when a result changes?** Suppose accuracy at site A rises from 93.2% to 94.1% while site B stays at 93.2%. Update the [bound values](docs/WORKFLOW_EN.md#bound-manuscript-values) for A, then check the abstract, captions and response letter for manually entered values and derived claims. A gained 0.9 percentage points. B's value should stay intact. [Revision checks](docs/WORKFLOW_EN.md#review-a-revised-latex-manuscript) help locate changed pages and unresolved references in the final build.

## Why use it?

- **Keep the evidence connected.** Link each claim to its experiments, result tables, figures, citations and manuscript location.
- **Make experiments recoverable.** Record immutable run identities, configurations, logs and terminal states; build tables from the declared run set.
- **Review the right uncertainty.** Separate script checks, scientific review and author decisions. Recheck the gates affected by a change.
- **Use the assistant you already have.** Shared `AGENTS.md`, a Claude Code entry point and a generic startup prompt; project-local adapters keep the workflow portable.
- **Load what the current stage needs.** Choose research, writing, figures or release profiles rather than install a broad global skill collection.
- **Keep the research yours.** The researcher owns the question, evidence interpretation, manuscript and publishing decision. AI supports the work and does not certify its validity.

## Start here

Download or clone this repository. Use Python 3.10+ and run these commands **from the distribution checkout**. The initializer uses only the standard library and creates a separate study outside this checkout.

```bash
python tools/project.py init ../my-study --agent generic --profile full --dry-run
python tools/project.py init ../my-study --agent generic --profile full
python tools/project.py check ../my-study
```

Choose the `--agent` value for your assistant:

| Assistant | Value | Open `my-study` and use |
|---|---|---|
| Codex | `codex` | `AGENTS.md` + project `.agents/skills/` |
| Claude Code | `claude` | `CLAUDE.md` + generated `.claude/skills/` copies |
| DeepSeek Harness | `dsh` | Explicitly provide `AI_START.md` and the relevant skill files |
| ZCode | `zcode` | Workspace `AGENTS.md`; explicit skill reading or project-scoped import |
| Other file-capable agents | `generic` | The startup prompt below and explicit file reading |

**Paste into your assistant after opening the new project:**

```text
Read AGENTS.md, AI_START.md and docs/00_start.md in this workspace.
Use English for our conversation unless I request another language.
First identify the current stage, existing evidence and missing decisions.
For a new study, help me define the question, data boundaries, success
criteria and budget. Load only the relevant stage and skill files.
Propose and complete the next useful action within the agreed scope;
report actual outputs and verification. Do not treat missing checks as passes.
```

The commands above include all 18 core skills. The assistant reads the skills needed for the current stage. To start with research skills only, use `--profile research` at initialization. You can later add writing and figure skills by running `python tools/project.py add ../my-study --profile writing figures` from the distribution checkout.

[Profiles, existing-project safety and dependencies](SETUP.md) · [Agent compatibility and official sources](docs/AGENT_COMPATIBILITY.md). The adapters supply files; live native discovery and tool use depend on the host. Detailed shared stage records are currently Chinese; the English workflow guide explains their purpose and IDs.

## One evidence chain, seven stages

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

The IDs shown are illustrative. Actual claims must resolve to the project’s recorded runs and artifacts; a link alone does not establish scientific validity.

## One palette per paper

Choose once using the main chart type and the largest number of series compared together. Each example below uses synthetic data and a different manuscript ID.

![Two curves use Xiaomi, three bar groups use Google, and five curves use Microsoft](resources/palette-demo.png)

For line and categorical scatter plots, the defaults are Xiaomi for 1–2 series, Google for 3–4 and Microsoft for 5 or more. Bars, boxes and categorical diagrams use Google for up to 3 groups and Microsoft for 4 or more. Prefer small multiples above 6 groups. Keep continuous scales, approved author colors and venue requirements.

Run this from a study with the figures profile, or ask your assistant to plan the palette with record 09.

```bash
python .agents/skills/scientific-figure-making/scripts/paper_palette.py --paper main --kind line --max-series 3 Model Baseline Control
```

This saves the mapping in `resources/palette-main.json`. Use `--preview` to inspect it without writing. Plot by series ID to retain colors across subsets, reordered legends and different chart types. Use a separate `--paper` ID for each manuscript. Existing files stay unchanged. See the [plotting example](docs/WORKFLOW_EN.md#figure-and-revision-checks).

## Design influences

More than 20 research and writing projects informed this workflow. The examples below connect each idea to a decision researchers make in their own projects.

| Research task | Selected projects | How the workflow uses the idea |
|---|---|---|
| Research questions | [AI Scientist-v2](https://github.com/SakanaAI/AI-Scientist-v2), [ResearchStudio](https://github.com/microsoft/ResearchStudio/tree/main/ResearchStudio-Idea), [POPPER](https://github.com/snap-stanford/POPPER) | Identify a rival explanation and design a control that separates the predictions. |
| Literature and evidence | [K-Dense Scientific Agent Skills](https://github.com/K-Dense-AI/scientific-agent-skills), [Nature Skills](https://github.com/Yuan1z0825/nature-skills), [meta-analysis-skill](https://github.com/O0000-code/meta-analysis-skill/tree/115ccdf19d06714b31627beba607f0f174b28225) | Trace claims to source passages and recompute pooled estimates. |
| Data and experiments | [walkforward-guard](https://github.com/neeljshah/walkforward-guard), [Polaris](https://github.com/ZJU-REAL/Polaris), [CheckList](https://github.com/marcotcr/checklist) | Replay features at the prediction cutoff and reconcile interrupted jobs before retrying. |
| Results and replication | [rliable](https://github.com/google-research/rliable), [PaperBench](https://github.com/openai/frontier-evals/tree/main/project/paperbench), [showyourwork](https://github.com/showyourwork/showyourwork) | Report per-task differences and compare independently reproduced values with preset tolerances. |
| Writing and figures | [Best-Paper-Writing-Skill](https://github.com/gulucaptain/Best-Paper-Writing-Skill), [PaperDraw](https://github.com/xzx34/PaperDraw), [AutoIllustrate](https://github.com/SakanaAI/AutoIllustrate) | Plan paragraphs around the argument and inspect connectors and labels at publication width. |
| Revision and delivery | [TexAgentBench](https://github.com/xrh917/Texagent-aaai), [Papilot](https://github.com/PapilotAI/papilot), [Tavotto](https://github.com/Tavotto/Tavotto) | Follow changes across files and check the final log, affected pages and reviewer replies. |

See the [full comparison](docs/COMPARISON.md) for more sources and implementation details. Setup installs the selected [core skills](docs/ECOSYSTEM.md) from this repository. It does not install the projects listed above. [NOTICE](NOTICE.md) covers the adapted materials distributed here.

## What's included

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

## Practical boundaries

Keep [data preparation](data/README.md) beside the inputs. Implement training and evaluation in `experiments/src/` and call them from `experiments/scripts/`. Look up each run in `experiments/registry/experiments.csv`. Use [figures.pptx](figures.pptx) for layouts. Save `comparison.py` and `comparison.pdf` side by side in [results/figures/](results/figures/README.md). Prefix diagnostic filenames with the run ID.

Keep source papers directly in `literature/` for one manuscript. With multiple manuscripts use `literature/<paper-id>/` and select individual shared files explicitly from `literature/_shared/`. Track evidence by manuscript in 03 and keep citation databases with the manuscript in `paper/`.

Adapters supply files and instructions; they do not guarantee every assistant's tool execution, scheduling or native skill discovery. Actual capabilities depend on your selected agent. Optional plotting/audit features list their own dependencies, and missing checks remain explicit rather than passed. No credentials, research data or global MCP configuration are bundled.

Researcher approval is required for external publication, paid compute, data sharing and final scientific claims. Configure those boundaries in `docs/00_start.md`.

MIT for this project's material; preserve the third-party notices in [NOTICE.md](NOTICE.md) and `licenses/`.
