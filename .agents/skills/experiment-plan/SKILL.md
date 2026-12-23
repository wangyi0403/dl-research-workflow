---
name: "experiment-plan"
description: "Design claim-driven experiments, baselines, metrics, ablations, statistics, run order, compute budget, and stop rules after method refinement."
---

# Experiment Plan

Turn an evidence-backed method into a compact, falsifiable experiment contract. Reuse the current scope, author decisions and resource authorization; ask only about missing boundaries that change the next action.

## Inputs

Read `AGENTS.md`, the current state in `docs/00_start.md`, the approved data view in `01_data_analysis.md`, Claim/Evidence IDs in `03_idea_report.md`, and the method in `04_methodology.md`. Consult `02_journal_scouting.md` only when a selected venue changes evaluation or reporting. For reproduction work, use the verified reproduction contract rather than reconstructing details from memory.

Resolve the referenced Dataset/Split IDs in 01 and any applicable venue requirement IDs in 02; missing identities remain pending rather than being invented in 05. Follow the route recorded in 00: a bounded pre-Gate-B pilot needs only its decision, inputs/access, readout, outputs, cost and stop rule; a review without new computation uses the applicable search/selection/extraction/synthesis protocol in the existing documents, without fictional training runs.

## Freeze the decisive comparisons

For each claim, specify:

- Exact claim and the least costly observation that separates the predictions in 03.
- Dataset version, independent analysis unit, relevant pairing or clustering, leakage-safe split and preprocessing fit boundary. Specify assignment, blocking or run-order controls when the study calls for them.
- Strong and relevant baselines, fair tuning/information/compute budgets and required controls. Identical optimizers or parameter counts are not universally fair across model families.
- Primary metric, direction, unit, aggregation, repetitions and uncertainty. For multiple tasks freeze the score scale, task weights, handling of failed runs and whether inference covers these tasks or a population.
- Immutable configuration, planned Experiment IDs, source/output paths and table/figure slots.
- Success and falsification thresholds, expected failure interpretation, resource ceiling and next action for supporting, contrary, indeterminate or invalid-test outcomes. Include positive, procedural or negative controls only when they distinguish a stated explanation; justify the control assumptions.

If a consequential metric depends on an implementation assumption, specify one known-answer, invariance or directional check and its domain conditions in 05. Record its observed result in 08. Prefer the smallest set that can change the decision. Include ablations, stronger simpler alternatives, robustness or external validation only when needed for a stated claim. Skip frontier-model, physical-model and generative-evaluation requirements when they do not apply.

Identify the project's evaluation/recomputation entry point, metric definitions and units, protocol version and actual model/data/split fingerprints. Retain sufficient statistics, reproducible predictions or a privacy-safe authoritative source needed to check the reported values. Verify the evaluator/aggregation against a small known-answer example when applicable; a finite number or intact file hash alone does not validate metric semantics. Put this contract in 05 and reference its execution and outputs from 06.

For a causal effect of a real intervention estimated from observational data, use the applicable causal design section in `docs/05_experiment_plan.md`. Record the estimand, timing and comparator, identifying assumptions, planned diagnostics and how failures or uncertainty affect the claim. Match the estimator to the design and record any outcome information already seen when freezing the analysis.

## Execution order and stopping

Order work by decisive information and cost: data/metric checks and a small local smoke, strong controls, the candidate method, then the necessary discriminating checks. A different order is valid when it tests a linchpin more cheaply. Separate must-run from optional experiments. Base cost estimates on measurements, comparable runs or stated assumptions; unknown cost is not confirmed feasibility. A bounded profiling step may resolve it within the existing authorization.

Distinguish an estimated or between-run time budget from an enforced process timeout. State which process/job may be stopped, how partial artifacts are preserved, and who resumes the workflow. A decisive failure or budget ceiling blocks the affected path; it does not authorize unlimited tuning, weaker comparisons or a new research direction.

## Update existing project artifacts

| Artifact | Owns |
|---|---|
| `docs/05_experiment_plan.md` | Claim-to-experiment matrix, evaluation contract, priority, cost and Gate B |
| `docs/06_result_tables.md` | Traceable result-table skeletons; values remain pending until executed |
| `experiments/registry/experiments.csv` | Per-run identity, configuration/data/code versions, status and provenance |
| `docs/07_experiment_tracker.md` | Active controller binding, failure diagnosis, cumulative repair count and approved deviations |

Preserve established headings and records. Never replace `07_experiment_tracker.md` with a second TODO/Running/Complete table or overwrite prior run/config evidence. Link to the registry by Experiment ID. Each planned result cell identifies its metric, analysis unit, uncertainty and intended source; do not insert expected numbers as results.

Run `research-quality-gate` Gate B once the contract is reviewable. State the highest-risk assumption, permitted first run and any remaining blocker. A filled plan is not execution evidence.

## Conditional references

- `references/baseline-selection.md`: closest-work and baseline choice needs further detail.
- `references/ablation-design-guide.md`: a component or mechanism needs a discriminating intervention.
- `references/design-and-power.md`: assignment, confounding, interactions, sample size, repeated decisions or cross-task comparisons need justification.
- `references/evaluation-extensions.md`: generative/agent, physics-informed/numerical, or uncertainty-aware engineering surrogate evaluation.
- `references/code-template.md`: implementation scaffolding is needed; adapt it to the approved project and retain its provenance.
