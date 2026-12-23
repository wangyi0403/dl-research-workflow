# Evidence-driven workflow

[English](WORKFLOW_EN.md) · [中文完整流程](WORKFLOW.md)

This guide explains the Stage 0–6 contracts. Numbered records own their evidence;
`00_start.md` points to the current stage, authority and next action. Preserve an
existing study's approved question, methods and artifacts before continuing.

## Stage 0 — Scope and setup

Define the research question, success and falsification criteria, data access,
resource limits, permissions and expected deliverables in `00_start.md`. Verify
the project environment and available tools. A seed idea is not novelty evidence.
The researcher determines scientific direction and external-action authorization.

For numerical studies, verify numerical error and reference solutions. Reviews track extraction and synthesis rather than training runs. Existing manuscripts and older results re-enter at the first affected stage.

## Stage 1 — Evidence, questions, methods and experiments

**1A: Data.** Use `research-data-audit` to examine observation units, missingness,
leakage, splits, balance and temporal/spatial structure. Record dataset identities,
sources, transformations and a representative running example in record 01.
Keep raw data immutable and distinguish public, restricted and licensed assets.

**1B: Venue.** Use `journal-scout` when venue constraints affect the study. Verify
the current scope, article type, author instructions, data/code policy and relevant
recent work; record requirements and versions in 02. Reuse an already chosen
venue and check changed requirements instead of restarting selection.

**1C: Questions.** Use `research-ideation` to generate evidence-backed candidates,
compare recent work, test feasibility and keep alternatives. Record each question,
claim, source identity, support location and unresolved assumption in 03.
For engineering work, connect the practical problem to the actual contribution. Add a discriminating mechanism or transfer test only if the proposed claim depends on it.

**Gate A:** Check question substance, credible evidence gap, testability, data
availability, feasibility and alternatives. An untested mechanism is unresolved;
a mechanism contradicted by decisive evidence cannot be rescued by larger compute.
Failing A routes back to evidence, scope or a different question.

**1D: Method.** `research-refine` formalizes the problem, assumptions, notation,
minimal mechanism, comparisons, limitations and resource needs in 04. Add a module
only when it supports a claim or diagnostic purpose; established components alone
do not establish scientific novelty. If a claim relies on a new quantity, derive a case
with a known null or invariant response and a contrasting case with a known response.
Check both against the implementation through 05 and 08.

**1E: Design.** `experiment-plan` maps claims to datasets, fair baselines, metrics,
uncertainty, ablations, robustness and failure-first decisions. Prepare 05–07 before
formal runs. For reproduction, specify the implementation, execution command, expected artifacts and comparison tolerance for each target in [05](05_experiment_plan.md). Report which targets the independent run matched in [12](12_release_readiness.md).

For time-dependent inputs, replay selected prediction times using only records available then. Keep the training fit fixed and check its cutoff separately. Inspect label delays, late revisions and overlapping windows in [01](01_data_analysis.md).

For mechanism claims, choose a comparison where the proposed mechanism and its strongest alternative predict different observations. A control that fails to train leaves the explanation open. Plan any interim decisions and error control before examining results.

For expensive alternatives, 05 can specify a representative development subset, a strong
baseline and a budget for screening after Gate B. Define when to scale up, stop,
or defer judgment because the subset cannot test the claim.

**Gate B:** Verify the comparison or synthesis protocol, inclusion rules, independent units, uncertainty, budget and decision criteria. For predictive work, check split integrity, model selection and held-out testing. For reviews, check search, screening, extraction and evidence quality. Match engineering and mechanism checks to the actual claim.

Formal experiments and method comparisons require Gate B. A previously authorized feasibility pilot may run earlier under 05 with an explicit question, readout, budget and stopping rule. Use the same registry for every run and record any test exposure.

## Stage 2 — Run and interpret experiments

Where a scientific conclusion relies on metric implementation, predeclare a discriminating behavior check in 05. For instance an ID-matched score should be invariant to row order. Compare expected and actual outcomes in 08 and resolve failures before promoting the claim.

Verify a minimal batch, metrics, checkpoints, logs, seeds and expected costs before
training. External servers or paid compute require matching authorization.

`experiment-runner` records each actual run with a new immutable experiment ID,
configuration hash, data/split identity, code revision, environment, hardware,
command, timestamps, log/result paths and terminal state. The CSV registry points
to the run's original state file. The tracker in 07 explains decisions and deviations;
its active-run view is derived from real run records.

Keep one registry/scheduler owner. Monitoring requires a real run or pending request
and explicit user intent; an unchanged running state stays quiet. A bounded,
evidence-based repair is permitted within authorization, with at most three attempts
for the same failure and phase across handoffs, subject to stricter budget or gate limits. Stop at the limit unless additional attempts are approved.

On resumption, reconcile the live job, recorded state and last handled event in [07](07_experiment_tracker.md) before submitting anything. A child can exit successfully while the runner reports a missing output. Keep the recorded failure and withhold the affected batch from aggregation.

Record estimates, uncertainty, failures, contradictions, resource use and provenance
in 08. `result-to-claim` assigns promote, weaken, reject or collect-more-evidence
to the relevant claims. Use the independent unit defined in 05. Preserve pairs and clusters. For multiple tasks, apply the planned weights and scale, then show the individual differences and missing runs alongside the aggregate.

If an ablation warrants a component change, compare the candidate with the current
version under the frozen selection rules. Reuse existing evidence or run the smallest
decisive comparison within budget. Record the choice in 08 and the adopted method in 04.

**Gate C:** Check the frozen protocol or disclosed deviations, statistical meanings,
traceability, contradictions and evidence-calibrated conclusions. Protocol errors
route to corrected design/runs; insufficient evidence routes to a narrower claim;
a failed idea can return to Stage 1. Do not silently drop failed or missing runs.

## Stage 3 — Argument, figures and tables

`paper-plan` defines article type, central answer, contribution chain, reader path,
evidence positions and figure/table functions in 09. Organize by scientific
questions and dependencies, not the order in which the project happened.
Adapt the writing structure to the article, venue and already approved manuscript.

**Gate D:** The argument and contribution match verified evidence and recent work;
each section and figure supports the central answer; meaningful limitations have a
place; wording agrees with the claim status.

Use `scientific-figure-making` for data figures and `paper-illustration` for conceptual
figures. Preserve numerical inputs, plotting code, units, uncertainty, labels and
claim identities. Keep plot code and outputs side by side under `results/figures/`. Compose panels in the root `figures.pptx` and record the slide, provenance and final-size checks in 10.

**Gate E:** Figures and tables are reproducible, accurate, traceable and legible,
with consistent captions and scientific meaning. Internal drafting can defer prose consistency or final layout of a non-decisive illustration with settled scientific content. Record each outstanding task in 10 and close it before Gate F passes.
Critical unknown scientific evidence or failed figure validity cannot use this route.

### Figure and revision checks

For a key figure with no settled design, compare two or three layouts using the same evidence. Record the choice in 10. Use editable sources for diagrams and reproducible code for data plots. For style changes compare Matplotlib data snapshots with `plot_guard.py`. For a new manuscript, use the [project presets](../resources/author-figure-style.json).

Choose once using the main chart type and the largest number of series compared together. Each example below uses synthetic data and a different manuscript ID.

![Two curves use Xiaomi, three bar groups use Google, and five curves use Microsoft](../resources/palette-demo.png)

For line and categorical scatter plots, the defaults are Xiaomi for 1–2 series, Google for 3–4 and Microsoft for 5 or more. Bars, boxes and categorical diagrams use Google for up to 3 groups and Microsoft for 4 or more. Prefer small multiples above 6 groups. Keep continuous scales, approved author colors and venue requirements.

Run this from a study with the figures profile, or ask your assistant to plan the palette with record 09.

```bash
python .agents/skills/scientific-figure-making/scripts/paper_palette.py --paper main --kind line --max-series 3 Model Baseline Control
```

The command saves `resources/palette-main.json`. Add `--preview` to inspect a choice without writing. Give each manuscript its own ID. Add the installed figure skill's scripts directory to the import path and supply your own axes and data.

```python
from paper_palette import paper_palette

series = ["Control", "Model"]
styles = paper_palette(series, paper="main", kind="line")["styles"]
for key in series:
    ax.plot(x, values[key], label=key, **styles[key])
ax.legend()
```

Use the following examples from a project root with the corresponding profiles installed. Supply actual filenames, labels and placement widths. File checks require the relevant Python packages in the figure skill requirements, including pypdf and PyMuPDF for PDF checks. Page previews also need latexmk, a recent LaTeX distribution and Pillow.

```bash
python .agents/skills/scientific-figure-making/scripts/check_figure.py results/figures/plot.pdf --strict --display-width-in 3.4
python .agents/skills/scientific-figure-making/scripts/preview_figure.py --label fig:case results/figures/plot.pdf
python .agents/skills/paper-audit/scripts/revision.py diff old.pdf new.pdf --preview
```

Use verified venue requirements from 02. For repeated builds lacking dependency tracking, register only verified outputs with `figure_links.py record OUTPUT INPUTS...`. Run `figure_links.py check --output OUTPUT` after an input changes. Gate mode checks links for registered manuscripts. Rebuild and verify affected outputs before updating a binding. Unregistered inputs still need review. For implementation details see the figure skill’s `references/publication_checklist.md` and paper-audit’s `references/AUDIT_GUIDE.md`.

When editing diagrams, route connectors before placing labels. Check collisions within each panel and after export at manuscript width. Preserve intentional overlays.

## Stage 4 — Draft and verify the manuscript

### Bound manuscript values

When a verified result will appear repeatedly in LaTeX, create `paper/result-bindings.json` in the study. For example, the following binding expects a CSV in `results/tables/summary.csv` with a unique matching row. Adapt the names and selector to your real data.

```json
{"manuscript":"main.tex","values":{"Recall":{"table":"summary.csv","where":{"method":"proposed","split":"test"},"column":"recall","display":"fraction-as-percent","decimals":1}}}
```

Include `\input{generated-values}` in the main manuscript and use `\ResearchValueRecall{}` in prose. From the study root, with the writing profile installed:

```bash
python .agents/skills/paper-audit/scripts/bind_result_values.py write --project .
python .agents/skills/paper-audit/scripts/bind_result_values.py check --project .
```

One generated TeX file carries all declared values. Use number for a value already on its reporting scale. Fraction-as-percent multiplies by 100 and adds a percent sign. Round to the declared decimal places (ties to even). Check the source calculation, unit, denominator and displayed PDF. Only explicit bindings are covered by this numerical check.

### Review a revised LaTeX manuscript

Follow changed numbers or terms through the text, tables, captions, appendix and any reviewer response. Match the dataset, split and model version before changing an occurrence. Recompute differences and rankings from unrounded results.

After a successful build with the project's engine and bibliography workflow, screen the final engine log from that build. Replace the example path with the actual log.

```bash
python -B .agents/skills/paper-audit/scripts/revision.py tex-log paper/build/main.log
```

Use a single engine log. Exit 0 means no recognized issue, 1 calls for review and 2 means the check could not finish. Check the PDF directly for numbering, links and layout. After moving a float, inspect the original and new locations and adjacent pages until pagination stabilizes. See [11](11_pre_submission_audit.md).

### Drafting and review

`paper-write` starts after the argument and critical evidence are ready and the
appropriate D/E conditions hold. Use the project's chosen drafting language; a
Chinese review draft followed by English LaTeX is the default workflow, not a
requirement for every venue. `academic-humanizer` improves prose while preserving
scientific meaning, evidence strength and the author's intended judgment.

Keep title, abstract, introduction, principal displays and conclusion aligned to
one supported promise. Verify references and numerical consistency using
`citation-verification` and `claim-numerics-audit`; record checks in 11. Current
institution/venue rules determine AI use and disclosure. Do not optimize for AI
detector scores or invent author, ethics or availability statements.

**Gate F:** The target-language source is stable, references and numbers are checked,
evidence links are complete, pending E tasks are closed, applicable format and
disclosure requirements are verified and the compiled or rendered manuscript is checked. For Word or Markdown use the text screen in 11 and review unsupported content directly. Run the audit gate for TeX, Typst or PDF. Automated checks alone do not establish scientific approval.

## Stage 5 — Review and repair

`paper-audit` combines relevant methodological, editorial, domain, literature or
critical perspectives. Keep script screening separate from actual review findings.
Reviewers see evidence and rubrics rather than the desired verdict. Consolidate
by evidence and consequence, retain supported disagreement and separate reviewer
and editor roles when independence matters.

Classify severity as major, moderate or minor, and distinguish an issue from an
optional suggestion. Connect real reviewer replies to completed revisions, their
locations and affected checks. Plans cannot be reported as completed changes.

Use at most four evidence-based review/repair rounds and stop early when decisive
issues are resolved. Escalate stagnant scientific tradeoffs to the researcher.
Recheck changed evidence and bind each review outcome to the actual manuscript version.

## Stage 6 — Local submission and release readiness

`cover-letter` and `research-publication` prepare reviewable local materials after
the venue and manuscript are stable. Check authorship, conflicts, funding, ethics,
data/code rights, references, figures, files, reproduction commands and checksums.
Separate public, restricted and non-redistributable assets in 12.

Uploading, submitting, creating a DOI or sending messages requires the relevant
user authorization. Preparation is not publication and a generated release checklist
does not establish that its requirements were met.

## Gate outcomes and changes

Findings use pass/warn/fail/unknown, with evidence, impact, owner and next action.
Overall gate decisions are PASS, CONDITIONAL or FAIL for the reviewed artifact version.
CONDITIONAL names allowed progress, outstanding tasks and expiry conditions. A
critical unknown or blocker prevents dependent work.

| Change | First gate to revisit | Consequence |
|---|---|---|
| Question, mechanism, novelty or decisive feasibility | A | Revisit B and affected downstream contracts |
| Data, split, baseline, metric, model selection or statistical protocol | B | Update design before dependent runs; recheck existing results at C |
| New evidence, corrected analysis, conflicts or claim strength | C | Update claims, then affected D–F items |
| Article type, argument or evidence position | D | Recheck affected E/F items |
| Figure data, plotting code or visual encoding | E | Also revisit C when numbers or interpretations change |
| Manuscript, citations, numerics or disclosures | F | Return upstream if the change exposes an earlier problem |

Keep unaffected checks. On resumption, compare the next action to the frozen
question, criteria, protocol and artifact versions. Reuse existing records rather
than create parallel memory or scheduling state. Completion requires the actual
deliverables and applicable verification, not merely initialization or run startup.
