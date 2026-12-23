---
name: "paper-illustration"
description: "Create non-data scientific figures such as method diagrams, mechanisms, and conceptual schematics; use editable vector tools when appropriate."
---

# Paper Illustration

Create or guide the creation of non-data scientific figures while preserving an editable source, claim linkage, and visual verification. A prompt is an intermediate artifact, not the default final deliverable.

For unsettled key figures compare layouts under the same constraints. See `docs/FIGURE_STANDARD.md` and the project style profile for optional presets.

## Principles

- Honor the project and venue. Reuse the manuscript palette for named methods, conditions and categories. For new work, follow the figure standard in 09 and `docs/FIGURE_STANDARD.md`. When available, plan colors with the sibling scientific-figure-making skill before composing panels. Keep continuous scientific color scales.
- Preserve consistent terminology, visual hierarchy, line weights, and accessible redundant encodings across the manuscript.
- Choose editable vector diagrams when precise structure or future editing matters. For non-data concept, method or workflow figures, honor an explicit user preference for built-in image generation; verify every label and relationship against the figure contract. Generated pixels are not an editable vector source.
- Every figure must identify its Claim/Chain ID, narrative role, source material, and limits of interpretation.

## Process

For each figure in the paper plan:

### 1. Freeze the figure contract

Use the current author's figures and, when present, `resources/author-figure-style.json` for visual conventions. Select subject-relevant layouts from primary papers. For a method comparison align the unchanged backbone and highlight the intervention. For localization carry one verified example from full context to region, label and output. Keep source IDs and distinguish evidence from layout references. For complex editable figures, test a likely change on a copy, then inspect the saved export for stale text, detached connectors or changed data. Report the actual edit tested in 10.

Record:
- Figure content and layout
- project/venue style constraints
- Spatial arrangement
- What each element represents

Store new figures directly in `results/figures/` with one stable filename stem per figure, such as `method.pptx`, `method.pdf` and `method.png`. Keep associated build code and checks in that same flat directory. Do not create per-figure or per-run subfolders. When composing panels in PowerPoint, use the project-root `figures.pptx` as the editable starting point. Record the slide and individual sources in 10. Preserve existing project paths and author files.

**Done when**: the figure purpose, claim, content, layout, terminology, style constraints, and acceptance criteria are explicit.

### 2. Select the production route

- Architecture, flow, process, concept, or editable schematic: choose a diagram capability when editability is required; an explicitly requested image-generation route may supply the visual version. If both versions are retained, keep their semantics consistent.
- Composed product/UI view: use the available design capability when appropriate.
- Scientific illustration or bitmap material: use the available image-generation capability when it matches the content or the user's requested visual style. Quantitative charts remain generated from verified data and code.
- User hand-drawing: use a detailed prompt/reference pack only when the user explicitly chooses that route.

**Done when**: the selected route matches the scientific content and required editability.

### 3. Produce the figure

Create the requested final asset and a reviewable preview using the selected capability. Retain an editable source when required; do not describe a generated bitmap as editable. For a cropped draw.io figure intended for LaTeX, use the installed CLI's `--crop` PDF export when supported; inspect the complete diagram and its PDF page bounds before inclusion, because a default page export may clip wide diagrams. For an unchanged experimental panel, cite the original run artifact in 10. Name new diagnostic outputs with their experiment ID as a filename prefix, for example `results/figures/E001_loss.png`. Do not fabricate scientific objects, causal links, quantitative values, or experimental outcomes for visual completeness.

**Done when**: the requested asset and preview exist, any required editable source is available, or the user has explicitly requested a prompt-only handoff.

### 4. Verify

Inspect the rendered figure at expected manuscript size. Check clipping, overlap, reading order, terminology, arrow meaning, color accessibility, caption consistency, and whether the visual supports no stronger claim than the evidence permits.

**Done when**: programmatic or visual QA is complete and material uncertainties are recorded.

### 5. Record and hand off

Update `docs/10_figure_report.md` with the Claim/Chain ID, source path, preview/export path, caption status, QA result, and remaining author decisions.

**Done when**: the final figure and editable source are traceable and pass the Figure Design Checklist.

## Figure Design Checklist

Before final production, verify the figure contract addresses:
- [ ] Clear visual hierarchy (most important element largest/most prominent)
- [ ] Color semantics consistent with paper conventions
- [ ] All text readable at expected print size and compliant with the target venue
- [ ] No unnecessary decorative elements
- [ ] Self-contained: understandable without reading the paper
- [ ] Journal-compliant: no color-only information (colorblind-safe)

## Output

- figure-specific files directly under `results/figures/` and the project-root `figures.pptx` when arranging panels
- editable vector/design source for structured figures
- reviewable PNG/PDF/SVG export as appropriate
- optional local materials or figure-specific notes when needed
- corresponding entry in `docs/10_figure_report.md`

## References

| File | Open when |
|------|-----------|
| `references/figure-type-selection.md` | Deciding which figure type fits the content. |
| `references/ai-reference-to-pptx.md` | Laying out editable PowerPoint panels, checking label collisions and reviewing exported connectors. |
| `references/architecture-patterns.md` | Choosing visual layout. 7 common scientific figure motifs (pipeline, comparison, zoom-in, etc.) with rules and anti-patterns. |
| `references/color-palette.md` | Selecting a project-appropriate accessible palette and checking grayscale interpretation. |
