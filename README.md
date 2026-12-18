# DL Research Workflow 4.3

**From a research question to an auditable paper.**

[English](README.md) | [简体中文](README_CN.md)

[Quick start](#start-here) · [Figure palettes](#one-palette-per-paper) · [Workflow](docs/WORKFLOW_EN.md) · [Design comparison](docs/COMPARISON.md)

![Version](https://img.shields.io/badge/version-4.3.1-2563eb)
![Core skills](https://img.shields.io/badge/core_skills-18-16a34a)
![Agent interfaces](https://img.shields.io/badge/agents-Codex_%7C_Claude_Code_%7C_generic-7c3aed)
![License](https://img.shields.io/badge/license-MIT-475569)

Trace a claim in a manuscript back to the figure, results, recorded runs and inputs that support it. Researchers decide the question, interpret the evidence and approve submission. Assistants carry out the checks needed at each stage.

![Seven research stages and six scientific checks, from initial scope to the local submission package](resources/workflow-en.png)

**When results change, find what needs updating.** [Bind manuscript values](docs/WORKFLOW_EN.md#bound-manuscript-values) to verified CSV cells and track the figures and compiled papers that depend on them. During review, [compare rendered drafts, locate PDF annotations and check reply excerpts](docs/WORKFLOW_EN.md#figure-and-revision-checks).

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

## How this differs from other research-agent projects

Developed through research practice, this template draws on design experience from Nature Skills, K-Dense, AI Research Skills, Academic Research Skills, and automated research/literature-review projects. It organizes those patterns into a researcher-led chain: **question → protocol → recorded run → evidence → figures → manuscript**, supported by Stage 0–6, Gate A–F and persistent records.

| Design influence | Pattern considered | How this template organizes it |
|---|---|---|
| [AI Scientist-v2](https://github.com/SakanaAI/AI-Scientist-v2) | Autonomous research and experimental iteration | Stage-based progress with budgets, stop rules and checked artifacts |
| [ScientistTwo](https://scientist-two.github.io/) | Screen candidates on a subset and refine methods using ablations | Test costly candidates on development data, then use prespecified performance and cost criteria to keep, remove or replace components |
| [meta-analysis-skill](https://github.com/O0000-code/meta-analysis-skill) | Calibrate extraction against human readings and compute pooled results with statistical scripts | Check error-prone fields on representative studies and trace a pooled estimate back to its source values and script output |
| [Agent Laboratory](https://github.com/SamuelSchmidgall/AgentLaboratory) | Literature–experiment–report role collaboration | Handoffs carry question, claim and run IDs; the lead agent verifies integration |
| [AI-Researcher](https://github.com/HKUDS/AI-Researcher) | Connecting ideas, research execution and manuscripts | Persistent project records across stages, with replaceable tools and researcher decisions |
| [AI Research Skills](https://github.com/Orchestra-Research/AI-Research-SKILLs) | Reusable research skills and ideation lenses | 18 focused skills organized around Stage 0–6 and Gate A–F; question-quality references retain attribution |
| [K-Dense Scientific Agent Skills](https://github.com/K-Dense-AI/scientific-agent-skills) | Systematic literature workflows, citation checks and scientific visualization | Literature supports testable claims; figures trace to recorded runs and data without requiring the whole library |
| [Nature Skills](https://github.com/Yuan1z0825/nature-skills) | Structured literature processing, academic expression and figure workflows | Literature, claims, figures and manuscripts connect through shared stage records and checks |
| [Academic Research Skills](https://github.com/Imbad0202/academic-research-skills) | Research–writing–review–revision loops | Review findings bind to manuscript versions; repairs recheck affected gates |
| [PaperOrchestra](https://github.com/Ar9av/PaperOrchestra) | Skill-based paper pipelines and quality assessment | Review perspectives follow the actual risk, with evidence and completed repairs as acceptance criteria |
| [Best-Paper-Writing-Skill](https://github.com/gulucaptain/Best-Paper-Writing-Skill) | Exemplars matched to the purpose of a passage | The paper plan records how an example builds its argument and which assumptions the current evidence supports. |
| [PaperDraw](https://github.com/xzx34/PaperDraw) | Figure planning and proofing | Compare layouts with the scientific content held fixed and inspect the result at manuscript column width. |
| [Papilot](https://github.com/PapilotAI/papilot) | Revisions anchored to the rendered page | Trace comments to source locations and verify the revision against the rendered paper and response. |
| [paper-ai-detector](https://github.com/chengqing198-lang/paper-ai-detector) | Local changes in writing style | Use a shift in voice to guide rereading. Authorship is never inferred from a score. |
| [Tavotto](https://github.com/Tavotto/Tavotto) | Multi-panel layouts and local edits | Inspect panels at print size and verify that styling preserves data and axis limits. |

Literature-workflow influences also include Research Literature Review, AIPOCH Systematic Review, Medical Imaging Review and Research Superpower. See the [full design comparison](docs/COMPARISON.md) for each mapping.

These are design influences and implementation emphases. **Design influence, adapted material and bundled code are distinct relationships.** See [sources and distribution scope](docs/ECOSYSTEM.md) for the 18-skill boundary and [NOTICE](NOTICE.md) for adapted-material attribution. This is not a measured ranking of scientific or manuscript quality.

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
