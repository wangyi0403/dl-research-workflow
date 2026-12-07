---
name: "claim-numerics-audit"
description: "Check manuscript numbers against experiment records, figures, tables, configurations, and units; report mismatches without silent edits."
---

# Claim Numerics Audit

Audit numerical assertions in the manuscript against their traceable research artifacts. The audit distinguishes results, uncertainty, configuration values, and reference noise instead of matching raw numbers mechanically.

1. Read `AGENTS.md`, the LaTeX/Markdown manuscript, `docs/05_experiment_plan.md`, `docs/06_result_tables.md`, `docs/07_experiment_tracker.md`, `docs/08_analysis.md`, `results/data`, and the cited figure/table sources.
2. For each reported numerical claim, record manuscript location, value and unit, comparison direction, Claim ID, and its applicable Evidence/Experiment ID, source passage, table, figure or configuration. Ignore unambiguous equation labels, page numbers, and bibliography years unless they are used as a claim.
3. Check value, rounding, unit, denominator, split, seed aggregation, uncertainty interval, and comparison direction. For physical-unit conversions or propagated measurement uncertainty, read [units-and-uncertainty.md](references/units-and-uncertainty.md). Treat a real mismatch, stale source, or untraceable number as an issue; do not set arbitrary tolerances that hide a material discrepancy.
4. Verify superlatives and deltas against the appropriate comparison set. A task result may support an engineering claim without supporting a mechanism or generalization claim.
5. Update the affected “数字与论断核验” rows in the existing `docs/11_pre_submission_audit.md` during a project integrity audit. For a standalone check, return the findings in the requested format. Record the source and owner of each material mismatch; repairs follow the actual editing scope.

For manuscripts using the optional CSV bindings in record 06, run the paper-audit value checker in read-only mode. Inspect the rendered value, denominator, unit and sentence. Mark other numerical claims with their own evidence.

## Gate outcome

- Pass only when all material reported values and directions are traceable and no unresolved discrepancy changes the stated claim.
- Otherwise report `conditional` or `fail`, identify the smallest repair, and preserve the original record.
