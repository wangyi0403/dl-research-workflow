---
name: "result-to-claim"
description: "Assess which completed experiments support, weaken, reject, or leave claims unresolved; separate performance, mechanism, and generalization evidence."
---

# Result-to-Claim Gate

Use traceable results and evidence to set each Claim ID's permissible wording. Positive metrics do not justify a stronger story. Follow the research route in 00/WORKFLOW: actual computations require run provenance; reviews and historical results use their applicable source or retrospective-audit records without invented Experiment IDs.

1. Read the current state in `docs/00_start.md`, relevant Claim/Evidence IDs in 03, the protocol in 05, source index in 06 and linked results. Consult 07 and the corresponding registry rows, logs or configurations only where actual runs or deviations require them. Rebuild tables with their recorded generation command; 06 owns the schema/source index, not a second statistical protocol.
2. Identify the planned comparison, analysis unit, inputs, metric/readout, uncertainty treatment, reference or baseline, and stopping condition as applicable to the design. Record absent or incompatible sources instead of filling gaps from memory.
3. Resolve a failed prespecified behavioral check before interpreting the affected metric. Decide `promote`, `weaken`, `reject`, or `collect-more-evidence`. State the exact supported result, unsupported extrapolation and smallest next check that can change the decision.
4. For engineering research, judge task value under the stated conditions separately from any claimed mechanism, causal explanation or transfer. Require the corresponding discriminating evidence only when that stronger claim is made.
5. Record the decision, supporting Evidence/Experiment IDs, applicable uncertainty and next action in `docs/08_analysis.md`; preserve failed and null results. Update the same Claim ID in `docs/03_idea_report.md`: promote → promoted, weaken → weakened, reject → rejected, collect-more-evidence → needs-evidence. Keep one current-status table, with 08 retaining the rationale.

When an ablation changes a component decision, follow the ablation section of `docs/08_analysis.md`. Compare the candidate with the current version under the selection rules in 05. Reuse a decisive comparison, record whether to keep, remove or replace the component, and carry an adopted change back to 04.

## Decision rules

- Each reported value needs a traceable source and analysis scope. For new runs, retain configuration, data version/split, seed treatment and outputs; historical results follow the independent audit in 06, and literature values point to the actual source passage or extraction.
- Do not establish a mechanism from performance improvement alone; the proposed test must discriminate the claimed explanation from credible alternatives.
- For a causal effect estimated from observational data, compare the reported estimand, sample, identifying assumptions and diagnostics with the approved design in 05. Record the conditions still needed for the causal interpretation. If the design is unresolved, state the supported descriptive or associational result or the evidence needed for a decision.
- State the actual tested scope. One site, dataset, condition or seed does not establish a broader transfer claim.
- Check the analysis against 05, including any interim looks. Distinguish seed variability from uncertainty across subjects, sites or tasks. Where runs are paired, compute differences within the planned pairs. Reconcile missing pairs before aggregation. Do not invent repetitions or intervals for deterministic results.
- Invalid protocols route to design repair or rerun; insufficient evidence requires a narrower claim or more evidence; a defeated premise may require pivot or rejection. Advance manuscript repairs or reruns only within the current task and authorization.

Report the Claim ID table, Gate C decision, unresolved conflicts and smallest verifiable next action.
