# Portable setup

[English](SETUP.md) | [简体中文](SETUP_CN.md)

[Home](README.md) · [Copy the startup prompt](README.md#start-here)

## Prerequisites

Use Python 3.10+ and an assistant able to read project files. Setup uses only the standard library. Scientific execution needs the packages and tools required by the chosen study; these are not installed automatically.

## Interface details

| Interface | Setup option | Entry / discovery |
|---|---|---|
| Codex | `--agent codex` | `AGENTS.md`; canonical `.agents/skills/` |
| Claude Code | `--agent claude` | `CLAUDE.md`; additional `.claude/skills/` copies |
| DeepSeek Harness | `--agent dsh` | Shared file contract; explicitly provide `AI_START.md` and skill files |
| ZCode | `--agent zcode` | Workspace `AGENTS.md`; explicit skill reading or project-scoped UI import |
| Other file-capable agents | `--agent generic` | Explicitly read `AI_START.md`, `AGENTS.md` and selected skill files |

This table describes bundled file adapters, not a certification of every assistant, tool, operating system or model. Generic mode requires a capable file-reading assistant; native integrations for unspecified agents are not claimed.

DSH/ZCode modes retain the canonical project skill directory; they do not install a vendor plugin or modify global configuration. See [compatibility notes and official sources](docs/AGENT_COMPATIBILITY.md).

## Initialize a separate study

Skip this section if you already followed the README. This alternative starts with the research profile in a new sibling directory named `research-study`. Run the commands from the extracted distribution. Use the same `--agent` value in the preview and the actual setup.

```bash
python tools/project.py init ../research-study --agent generic --profile research --dry-run
python tools/project.py init ../research-study --agent generic --profile research
python tools/project.py check ../research-study
```

Use a separate directory outside the distribution checkout. Initialization checks all planned files for conflicts before writing and refuses to replace different content. New projects retain the local setup/check utility, so you can run `python tools/project.py check .` from the study directory.

## Select profiles

| Profile | Scope |
|---|---|
| `full` | All 18 core skills |
| `research` | Questions, data, methods, experiments, claims and gates |
| `writing` | Planning, drafting, language, citations, numerics and manuscript review |
| `figures` | Data visualization, illustrations and evidence checks |
| `release` | Local submission/release preparation |

To add writing and figure tools to `research-study`, run these commands from the original distribution. Skip this step for a study created with `full`.

```bash
python tools/project.py list
python tools/project.py add ../research-study --profile writing figures
python tools/project.py check ../research-study
```

Select individual skills with `--skill <name> ...`. By default, `add` preserves the existing adapter and research records. Only the 18 bundled skills are available through this tool.

## Dependencies and state

`paper-audit` uses ten project-local support scripts in `.agenthub/runtime/latex-paper-en/scripts/`. They are installed when the selected profile needs them and are not a nineteenth skill. Optional plotting packages are listed in `.agents/skills/scientific-figure-making/requirements.txt`.

`docs/00_start.md` is the scientific project state entry. `.agenthub/project.json` records the template version, installed skills and file adapter; it contains no credentials or absolute source path and is ignored by Git.

Place research inputs in `data/`, reference originals in `literature/`, and manuscripts and citation libraries in `paper/`. Record the question, library scope, data boundaries, evidence targets, budget, permissions and next gate in `00_start.md`. Then ask the assistant to follow the appropriate workflow stage. Initialization does not launch experiments or schedule monitoring.

## Existing studies

A study keeps the version it was created with. Compare `VERSION` and `skill-manifest.json` before applying changes. The `add` command is for profiles from the same version. To adopt selected changes, initialize a separate study, compare the relevant files and preserve the original study's custom skills, records, data and manuscript. Check the merged workflow against the study's actual outputs.

For a LaTeX submission, the writing profile includes the [final log check](docs/WORKFLOW_EN.md#review-a-revised-latex-manuscript). It reads an existing engine log. Use the project's own TeX installation to build the PDF.

## Check the package

```bash
python tools/project.py check .
python -B -m unittest discover -s tools/tests -p "test_*.py"
python -B -m unittest discover -s experiments/tests -p "test_*.py"
```

These verify setup, protected writes and experiment-table contracts. Scientific conclusions, source support, research ethics, figures and manuscript compilation need their own applicable checks.
