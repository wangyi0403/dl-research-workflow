---
name: "research-data-audit"
description: "Audit research data provenance, licensing, schema, quality, leakage, split integrity, and sensitive-data risks before modeling or after dataset changes."
---

# Research Data Audit

1. Read `AGENTS.md`, `docs/00_start.md`, and the current `docs/01_data_analysis.md`. Treat raw data as immutable. Record source, acquisition date, checksum and technical data facts in 01. Maintain license, permitted use, access and release decisions in 00 and reference them by Dataset/authorization ID from 01.
   For project-wide preparation read `data/README.md` and check the actual code in `data/`. Keep reusable format conversion and input checks there. Fit fold-dependent transformations only on training data in `experiments/src/`. A restricted folder is a classification label, not an access control.

2. Profile schema, units, ranges, missingness, duplicates, class/group balance, and suspicious identifiers.
3. Test leakage at the actual information boundaries of the design. For predictive models, audit the fit, tuning and assessment splits or folds for shared entities, time or space overlap, and near duplicates as applicable. For other designs, check observation timing or reuse only where it could affect an analysis or comparison.
   For time-ordered predictions, check each training label was available by the fit cutoff. Derive any exclusion gap from the horizon, release delay and allowed overlap. At representative prediction times, recompute a deterministic feature with and without records unavailable then, including late revisions. Keep the valid training fit and known-ahead inputs fixed. Compare the same entity and time within justified precision. Trace changes through joins, windows and imputation. Agreement at sampled cutoffs cannot clear a transform fitted on future data or validate the split by itself.
4. Validate label origin, adjudication, uncertainty, and post-outcome information.
5. Record every derived dataset as a reproducible transformation with input/output hashes. Separate sensitive or licensed data from shareable artifacts.
6. Pause only the affected use when provenance, permissions or split integrity are unresolved. Identify the missing evidence and continue independent checks.

Update `docs/01_data_analysis.md` with the data card, material issues, applicable leakage checks, transformations, and the approved analysis or modeling view. Link unresolved risks to the Stage 1E experiment plan rather than creating parallel audit files.
