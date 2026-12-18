---
name: "paper-plan"
description: "Plan an evidence-led paper from verified claims, results, and venue constraints. Use before drafting to map its narrative, sections, figures, limitations, and evidence."
---

# Paper Plan

Build the narrative before drafting. The plan must make it possible to trace every central statement to evidence and to distinguish the contribution from its implementation.

## Inputs and output

Start with the relevant rows of 09, approved claims in 03 and the evidence decisions in 08. Follow their links to the method (04), protocol (05), result sources (06), citations or venue requirements (02) where the decision depends on them. Reuse an existing inventory in 10 if available. For an outline or a targeted change, address only the requested scope. For a full project plan or an affected Gate D review, update `docs/09_paper_plan.md` and verify all applicable criteria.

## Workflow

When a passage relies on an exemplar, use its argument structure only where the current evidence supports the same move. In the relevant row of 09 identify the exemplar passage, the move, and the premise that must hold here. If that premise fails, plan the strongest supported comparison instead. A style example alone is not a citation for a finding.

1. Select the paper type, target reader and central claim. State the comparison or knowledge gap, tested conditions, evidence status and maximum permissible wording. Method, measurement, benchmark, theory, negative-result and systems contributions may require different evidence and ordering.
2. Build the contribution chain: problem → evidence gap → precise contribution → method or synthesis → decisive evidence → scope and limitations. Choose the necessary links for the actual paper type, including a literature review; do not require every paper to introduce a mechanism or method.
3. For engineering research, make the chain explicit: field problem and consequence → closest alternative and its relevant limitation → actual contribution → evidence needed for that claim. Mechanism and transfer claims require their corresponding tests. Do not frame a VLM, model family, or a collection of modules as the contribution by itself.
4. Organize necessary supporting claims around the central answer. For each, identify the reader question, required evidence, strongest concrete alternative, exact readout and any open evidence gap; reuse the project's existing Claim and analysis records. Order sections by the reader's dependencies rather than the project chronology. If the project provides `docs/WRITING_STANDARD.md`, instantiate its user-specific budgets in `docs/09_paper_plan.md`; current user instructions, approved structure and verified venue constraints take precedence. Do not invent content to fill quotas.
5. For new figures, identify the main chart type, maximum series shown together and stable series IDs in 09. Use one manuscript palette across figures. Select representations by reader task: prose for a simple fact, a table for exact lookup, a plot for patterns, an equation for a relation, and an algorithm for consequential sequence/state. Pair them only for distinct jobs. Put decisive evidence and interpretation-critical conditions in the main text; the supplement can hold exhaustive reproducibility detail. Quantitative displays must be reproducible, and method names agree with the methodology. Reuse the figure ID from 09 in 10. Plan new sources and exports directly in `results/figures/` with a shared filename stem per figure. Link unchanged run outputs in place.
6. Prewrite the limitations and permitted claims. Preserve evidence-supported boundaries, including coverage, weak signals, data quality, causal scope, and generalization limits; do not add generic disclaimers or promotional future work.
7. Conduct an independent local review using `$research-quality-gate` or a clearly separated critic pass. Check logical flow, claim-evidence alignment, missing decisive tests, closest-work positioning, figure plan, and venue feasibility. Record minimum fixes in the Gate D section.

## Rules

- A good outline is not an abstract expanded into headings. Each central claim needs a known evidence location.
- A task-performance gain does not automatically establish a mechanism explanation or transfer claim.
- A missing experiment is proposed only when positive, negative or inconclusive outcomes can change a claim or decision. Narrow a claim when that is the sufficient evidence-based repair; do not add every possible control or fix a paper around a favorable post hoc subset.
- Title, abstract, introduction, principal displays and conclusion express the same supported promise at different levels of detail. A scoped trade-off or a negative finding can be central when the actual evidence supports it.
- Use exact citation metadata only after verification; leave unresolved sources marked for verification rather than generating BibTeX from memory.
- Do not write the full manuscript, alter results, or submit material as part of planning.

Report the narrative spine, Claim/Chain-to-section matrix, figure/table plan, limitations, unresolved evidence, and Gate D decision.

When an engineering method paper needs a concrete introduction pattern, consult `references/intro-flowchart.md` as an optional example. Use it only where it fits the selected paper type and evidence; it does not set contribution counts or a mandatory section structure.
