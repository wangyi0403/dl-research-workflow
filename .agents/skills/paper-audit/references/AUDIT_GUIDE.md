# Audit Guide

Use the modes and runtime contract in `SKILL.md`. Run from the project with its existing Python and resolved Skill path.

| Requested scope | Mode | Actual completion |
|---|---|---|
| Fast source consistency screen | `quick-audit` | Executed checks and their limits |
| Scientific peer review | `deep-review` | Workspace preparation, actual review, verified findings and consolidation |
| Automated blocker check | `gate` | PASS / FAIL / UNKNOWN within the executed scope |
| Compare revised evidence | `re-audit` | Matched findings, changes in severity and gaps to verify |
| Prose precheck | `polish` | Diagnostic handoff to authorized writing |

`audit.py --mode deep-review` prepares evidence and prompts. It does not execute a reviewer committee or complete the scientific review. Follow `SKILL.md` to create actual findings, verify quotes, record review scope/status and render one requested view. Duplicate report views are not required.

## Read results by evidence

Inspect `check_runs` before interpreting findings. A skipped check is not a pass; an empty issue list does not establish novelty, correctness or submission readiness. Read optional scores under `SCORING_SYSTEMS.md`; do not map them to acceptance.

Gate exit codes are PASS 0, detected blockers 1 and incomplete coverage/runtime failure 2. A script PASS does not replace scientific review or the responsible author's submission decision.

PDF extraction, macro-heavy source and multi-file documents need checks against the actual manuscript. No parser provides complete mathematical verification or guaranteed section detection. Use the available format-specific tools where required and record extraction limits.

## Repair and re-audit

Prioritize verified validity, evidence, numerical consistency and reproducibility concerns. Assess severity by consequence and applicable requirements, not by the presence of a style pattern. Preserve uncertainty and negative results.

Compare consolidated review rounds with `scripts/diff_review_issues.py <old-final-issues.json> <new-final-issues.json>`. Keep a stable `root_cause_key` and check distinct consequences separately. Suggestions stay optional. For a fresh automated screen use `audit.py <paper> --mode re-audit --previous-report <prior.json> --format json`. Use the explicit findings array or prior JSON report for a reproducible baseline. Check that the prior count and coverage match the intended review. A quick screen matches text approximately and can miss prior scientific concerns.

Read `severity_change` first. The compatibility field `status` maps DECREASED to PARTIALLY_ADDRESSED, INCREASED or UNCHANGED to NOT_ADDRESSED, and NOT_REPORTED or UNRANKED to UNKNOWN. Every comparison requires verification. A missing or unmatched finding can reflect changed coverage, phrasing or location.

In `paper/review_notes.md`, check the actual change against the prior and revised passages, versions and affected evidence before recording full or partial repair, a persistent issue or regression. Keep unmatched items open until checked. When real reviewer comments are available, compare them with the same manuscript's earlier screen by underlying concern. Separate missed defects, unsupported alerts and reviewer preferences. A reviewer may omit a valid issue. Test recurring lessons on another manuscript before proposing a general rule.

## Word and Markdown screening

Run `scripts/screen_manuscript.py` on the original read-only paths. The first input is the clean DOCX or Markdown, with optional `--tracked` and `--response`. Parse the JSON and check each status. Exit 0 means no candidate or coverage gap was flagged in the requested text screens, 1 means review is needed and 2 means a read or argument error. `SCREENED` covers the reported checks only. `REVIEW` gives candidates to inspect. `NOT_CHECKED` requires a different parser or direct review for that check.

- Citations use one standalone References, Bibliography or 参考文献 heading, one record per paragraph/line, explicit bracketed numeric citations or simple first-author/year keys. Confirm ambiguities, automatic numbering, embedded citation fields, multipart documents, ranges, multilingual names and notes against the rendered manuscript. These heuristics cannot verify identity, source support or completeness.
- Locations are one-based main-document paragraph numbers (including table cells) or physical text lines, not page numbers. The tracked comparison ignores ordinary deleted and moved-from runs, normalizes whitespace and compares paragraphs. Inspect paragraph merges, formatting, deleted rows, equations, text boxes, images, headers, footers, comments and notes separately. Check the final file in the native format. Never accept revisions in the author's source to run the check.
- For the response, `Revised:`, `Revised text:`, `修改后正文：` or `修订后：` can introduce an exact excerpt on the same or next nonempty line. Keep contiguous Markdown excerpts together and use a blank line between excerpts and unrelated prose. A file submitted as a tracked version without detected revision elements requires manual verification. Verify its issue, location and surrounding context separately. Unmarked prose, paraphrases, multi-paragraph quotes, justified no-change decisions and promises of new experiments need direct review. Do not reformat a letter or put comments in a clean submission just for this tool.

## Revision checks

Run `python -B .agents/skills/paper-audit/scripts/revision.py` from the project root with one operation below. Use only what the edit needs. Output goes to stdout. Exit 0 indicates completion within scope, 1 requests review, 2 indicates incomplete execution. Read reported differences even on exit 0. Gate mode also checks the selected paper against registered figure links when the optional index exists.

- `tex-log PATH.log` screens the final engine log for unresolved references or citations, duplicate labels or destinations, rerun requests, missing glyphs and TeX errors. Supply the single engine log after all passes, excluding the combined console transcript. It cannot establish freshness, bibliography completeness or visual correctness. Follow the rendered checks in 11.

- `stage` copies paper/ and results/figures/ into a fresh tmp/revise-* folder, skipping standard build files and links. Use for major edits only. Keep the baseline, compile trusted copies in their own build folders with the established engine, check extra inputs and apply only the intended edits. This copy does not sandbox execution.
- `diff OLD.pdf NEW.pdf --sources old/main.tex paper/main.tex --scope section.tex --preview` compares compiled words across page breaks, flags possible moves and compares rendered pages at 96 dpi. The two main files enable source and citation comparison. Scope is optional and relative to each main file. Preview creates highlighted PNG pairs under tmp with red old and green new text. Check figures, equations, pagination, missing text and citation support on the actual pages. Changed files and citation paragraphs narrow review. Unparsed bibliography, changed macros, evidence or claim scope require direct review.
- `anchors ORIGINAL.pdf --annotated COMMENTS.pdf --target NEW.pdf` uses the matching SyncTeX build and local synctex command. Compile with -synctex=1 and retain original sources. Compare page appearance without annotations. Check the source candidate and reverse page match. Target relocation requires a unique intact quote. Rotations, scans, sticky notes, multi-line selections and changed or repeated wording require contextual review. Never copy stale line numbers into a response.
- `reply NEW.pdf paper/response.md --old OLD.pdf` checks marked excerpts against the current and prior PDF. Use existing issue headings like `## R1-C1` in paper/review_notes.md and the reply (one ID per subquestion). Optional separate notes lines `Evidence: results/tables/summary.csv` and `Experiment: E-001` check file presence and registry status with the primary result hash. Reuse 06 for full provenance. Use one marked paragraph per excerpt, e.g. `Revised: ...` or `修改后正文：...`. Page hints such as `page 3` use physical indices. Review differing printed numbers, line ranges, split excerpts, unchanged rebuttals, unmarked promises and evidence meaning directly. Existing free-form records need no conversion.
- `text paper/main.tex` flags invisible or mixed-script characters and repeated sentence starts. Also accepts Markdown, plain text and DOCX body text. Review context, technical symbols and intentional repetition. No automatic correction or authorship inference.

PDF operations use PyMuPDF. Markdown, text and DOCX response inputs reuse the screening reader above. Ambiguous matches stay open in the existing issue record.
