---
name: "claim-numerics-audit"
description: "Check manuscript numbers against experiment records, figures, tables, configurations, and units; report mismatches without silent edits."
---

# Claim Numerics Audit

Audit numerical assertions in the manuscript against their traceable research artifacts. The audit distinguishes results, uncertainty, configuration values, and reference noise instead of matching raw numbers mechanically.

1. Start at the requested passage, table or figure in the supplied format, including Word, Markdown, LaTeX or PDF. Follow record 06 to the final cell or binding in `results/tables/` and the supporting evidence. Consult 05 for definitions, 07 and `results/data/` for actual runs, and 08 for interpretation as needed. For quoted values, verify the edition, page, table, variant and units in the primary source. Check all material claims for a full audit.
2. For each reported numerical claim, record manuscript location, value and unit, comparison direction, Claim ID, and its applicable Evidence/Experiment ID, source passage, table, figure or configuration. Ignore unambiguous equation labels, page numbers, and bibliography years unless they are used as a claim.
3. Check value, rounding, unit, denominator, split, seed aggregation, uncertainty interval, and comparison direction. For physical-unit conversions or propagated measurement uncertainty, read [units-and-uncertainty.md](references/units-and-uncertainty.md). Treat a real mismatch, stale source, or untraceable number as an issue; do not set arbitrary tolerances that hide a material discrepancy.
4. Verify superlatives and deltas against the appropriate comparison set. If several values are attributed to one model, compare their actual variant and protocol across rows and tables, including any `same_as` constraints in 06. A task result may support an engineering claim without supporting a mechanism or generalization claim.
5. Update the affected “数字与论断核验” rows in the existing `docs/11_pre_submission_audit.md` during a project integrity audit. For a standalone check, return the findings in the requested format. Record the source and owner of each material mismatch; repairs follow the actual editing scope.

For changed results follow 11 across files. Recompute dependent deltas, ranks and summaries from verified source precision before rounding. Distinguish percentage points from relative change. Search for unbound prose and translated forms as well as macros. Preserve unrelated equal values, prior versions and quoted baselines. Flag ambiguous ownership for review.

For optional CSV bindings in 06, run the paper-audit checker read-only and inspect the rendered sentence. Direct repairs to the source table or binding as appropriate. Never patch a generated macro by hand.

## Gate outcome

- Pass only when all material reported values and directions are traceable and no unresolved discrepancy changes the stated claim.
- Otherwise report `conditional` or `fail`, identify the smallest repair, and preserve the original record.
