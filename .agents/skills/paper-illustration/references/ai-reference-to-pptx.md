# AI Visual Reference to Editable PowerPoint

Use this route when the user wants an AI-designed scientific schematic followed
by a visually faithful, editable PPTX. Reuse project-approved content, figures,
and author decisions; this is a production route, not another research stage.

## Separate content, style and evidence

Identify the figure's reader question, required entities, operations, labels,
dimensions and directed relationships from the actual method or approved
contract. Distinguish training from inference and frozen from trainable parts
when relevant. A layout reference supplies style, not another paper's modules,
experimental values or scientific conclusions.

Use the project's style profile directly when present. Ordinary style assets
belong in the template or current project and use relative paths. When the
current project supplies a source PPTX and PNG, check their versions and inspect
the relevant source slide before assuming they match. Keep local renders and
reconstruction files in the project. Built-in ImageGen
originals stay at their returned Codex-managed paths without automatic copying,
moving or deletion; record the path, prompt and use in the figure report. Read
the original path when constructing or comparing the local PPT.

Inspect both slide bounds and object extents: an author's complete figure may
extend beyond the slide canvas and be exported by its object bounds. A clipped
whole-slide render is not the full visual reference. Preserve the original and
use the actual full-figure export or an appropriately bounded inspection copy.

For mixed panels, choose an owner for every visible element:

| Content | Production and ownership |
|---|---|
| Schematic modules, tensors, arrows, labels and formulas | AI visual reference, then native PPT shapes, paths, text and connectors. |
| Curves, scatter points, distributions and statistical heatmaps | Verified data and plotting code; import the resulting plot for composition. Do not infer points or redraw curves from AI pixels. |
| Observed images, specimens, measured maps and computed attention maps | Original source image or an approved crop; retain provenance and do not regenerate its scientific content. |
| Photographic or illustrative material without a native reconstruction requirement | A disclosed, replaceable image object when appropriate. |

The same text or arrow must not remain both inside an imported image and in a
native overlay. A complete screenshot behind a few editable labels does not make
the meaningful diagram editable. Conversely, a legitimate data-plot or photograph
panel need not be traced into hundreds of PPT shapes.

## Learn the actual reference

Inspect the reference at its original aspect ratio. When the author's PPTX is
available, read the relevant source slide as well as its rendered image. Reuse
its geometric construction when useful: a tapered encoder, segmented vector,
feature grid, layer stack or operation node communicates more than a rectangle
containing its name.

Extract only useful parameters: canvas proportions, major module boxes, gaps,
font family and relative sizes, palette roles, gradient stops and angle, border
widths, arrowheads and routing, grouping, transparency and z-order. PPT line
widths are in EMUs (12,700 per point); DrawingML angles use 60,000 units per
degree. Group-local coordinates must be mapped before comparing positions.
Raw XML parameters do not prove that every renderer will reproduce the style.

Treat gradients, restrained shadows and layered geometry as purposeful style
choices when they depict tensors, hierarchy or depth in the supplied reference.
Do not impose a universal flat-only style, fixed font, or module-count limit.
Remove decoration that obscures the scientific relationship.

## Generate the visual target

Give the available image-generation tool the scientific contract, actual style
references and desired figure proportions. State which inputs supply content
and which supply style. Request concrete objects and relationships, including
which information must remain absent. Keep a correct scientific route explicit
rather than asking for a generic "high-end" diagram.

Inspect the actual returned image before reconstruction. Correct a reversed
arrow, invented module, wrong dimension, unsupported visual result or unreadable
label first. An attractive generated image is a visual target, not scientific
ground truth. Retain its returned path and the associated prompt.

## Trace with native PPT objects

Use the available presentation workflow directly. Match the target composition
before fine detail: canvas and panel proportions, module positions, then text,
vectors, network nodes, feature stacks, operation symbols and connectors. Use
native custom paths or editable curves where needed; preserve object grouping
and meaningful names so later editing is practical.

For crowded panels, reserve space for text at the final size. Route each edge between its intended ports, then position its label from the actual path. Check visible text bounds against other labels, arrowheads and unrelated shapes. Exclude intentional containment and masks. Resolve collisions in the panel before composition and recheck the export at manuscript width.

Keep source photos and Python plot exports as independent replaceable panels.
Do not reconstruct their underlying evidence through generative image editing.
Use vector plot exports when the presentation and final PDF preserve them;
otherwise use adequate-resolution raster output and disclose that representation.

Preserve executed build code or the actual editable source and any local assets.
Do not replace an author's existing deck or master merely to author a new figure.
If a required native effect is lost in export, inspect the saved OOXML or choose
an equivalent native construction; report any material remaining mismatch.

Normalize native path bounds to non-negative extents, using path coordinates or
flips for reverse directions. Verify actual arrows after export: connector
metadata can survive while a renderer omits the visible line. When needed use
editable directed paths and arrowheads, then inspect direction and attachment
semantics again. If the primary renderer is unavailable, use an existing local
renderer on the saved PPTX without editing managed runtime dependencies.

## Compare appearance and editability separately

Render the saved PPTX, not just a program's in-memory preview. Compare reference
and reconstruction side by side at identical proportions, then at manuscript
display size. An optional adjacent reference slide is useful during review; it
must stay distinguishable from the final figure.

- Scientific fidelity: exact labels, dimensions, direction, branching, nesting,
  training/inference distinction and factual scope.
- Native editability: meaning-bearing text, geometry and relationships exist as
  editable objects; retained image panels have identified sources and roles.
- Visual fidelity: composition, scale, spacing, typography, lines, gradients,
  layering and reading order reproduce the requested design, without clipping.
- Paper integration: the figure's PDF page bounds, final-size text, caption,
  numbering and surrounding layout survive actual inclusion in the manuscript.

Prioritize the largest identified mismatch, apply a targeted correction and
rerender the affected figure. Do not regenerate already suitable AI art to fix a
PPT layout defect, and do not chase antialiasing differences with no reading
impact. If repeated corrections cannot resolve a material mismatch, report its
location and a concrete next option. Structural checks cannot certify aesthetics;
author acceptance and the scope actually inspected are recorded as facts rather
than inferred from object counts or invented quality scores.

After the representative figure is suitable, apply its visual vocabulary to the
remaining inventory and verify every requested figure. Record AI reference,
PPT/build source, data/image sources, actual export, paper location and remaining
decisions in the existing figure report. Do not create a competing status ledger
or add a mandatory approval checkpoint when the user has already authorized work.

## Revise a local component without losing the figure

Keep stable object/group identities and their source/role mapping when a figure
has complex components. Before a substantial local change, retain a recoverable
editable version and identify the affected objects. Change the requested region,
render the saved result, and inspect its neighboring arrows, overlaps, masks and
labels as well as the whole composition. Preserve already-correct components.

If side-by-side inspection leaves a material alignment or occlusion uncertain,
use an overlay, difference view or focused crop on that region. Pixel differences
can locate a mismatch but do not measure scientific validity or overall quality;
ignore harmless rasterization differences. After a failed edit, restore the last
verified state or fix the identified object rather than accumulating blind edits.
Do not add a separate state machine or mandatory full-canvas pixel test to every
simple figure.

When PSD is explicitly requested for a complex illustration, apply the same
source ownership and revision principles with the available authorized Photoshop
workflow. Check real layers and the saved render. PPT, PSD, SVG and a single
embedded bitmap provide different editing capabilities; name the actual
deliverable and verify meaningful text/geometry separately from raster panels.
Do not install an editor/MCP, upload unpublished material or start a paid service
merely because a source workflow uses one.

## Design sources

Semantic decomposition and native-object ownership are informed by
[SciDiagram PPTX](https://github.com/HututuWorks/sci-diagram-pptx/tree/cc8f0030edf80eeab6e52849b8c39fe638466776)
and [Fig2Slide](https://github.com/Yutao-Yang/fig2slide/tree/0d1db3d4ab1407539afe5af7c2eabf2abf38d3a6).
The separation of visual generation and editable reconstruction is consistent
with [AutoFigure-Edit](https://github.com/ResearAI/AutoFigure-Edit/tree/16f3749e9d512bdf7b7b55c162307bc289750b7a),
whose SVG output is a different delivery format. These are method references;
reference-driven planning and visual critique are also illustrated by
[PaperVizAgent](https://github.com/google-research/papervizagent/tree/e088a8fff74cc363b6897c0843631fff76484908).
Their runtimes, OCR services and external model calls are not bundled here, and
these operations do not require separate agents.

Local component isolation, recoverable edits and region-focused comparison are
also informed by [Sci-PS Skill](https://github.com/SmBai1998/sci-ps-skill/tree/91a2ce8a1e3ec398abcdb925888090c9837e0e95).
The public [Cell CNS Figure workflow](https://github.com/yrui-cmd/cell_cns_figure/tree/a4ef1e90e5b14fcfaeba7d3cd48c7ff79fbea409)
illustrates checking the actual exported editable file. These are method
references, not runtime dependencies or evidence that one service outperforms
another.
