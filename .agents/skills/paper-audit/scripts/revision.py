"""Read-only revision checks. All page numbers are physical, one-based PDF pages."""
import argparse
import csv
import subprocess
from collections import defaultdict
from difflib import SequenceMatcher, unified_diff
import hashlib
import json
from pathlib import Path
import re
import tempfile
import unicodedata

from screen_manuscript import load, norm, revised_excerpts


def plain(text):
    return norm(unicodedata.normalize("NFC", text).translate(str.maketrans(
        {"ﬁ": "fi", "ﬂ": "fl", "ﬀ": "ff", "ﬃ": "ffi", "ﬄ": "ffl"})))


def sources(main):
    from check_bibliography import read_sources, bibliography_paths, load_verifier, extract_latex_citation_keys
    docs, errors = read_sources(main)
    files, keys, cites = {}, {}, defaultdict(list)
    for path, body in docs.items():
        name = path.relative_to(main.resolve().parent).as_posix()
        files[name] = path.read_text(encoding="utf-8-sig").splitlines()
        for para in re.split(r"\n\s*\n", body):
            for key in extract_latex_citation_keys(para):
                cites[key].append(plain(para))
    for path in bibliography_paths(docs):
        files[path.relative_to(main.resolve().parent).as_posix()] = path.read_text(encoding="utf-8-sig").splitlines()
        verifier = load_verifier()(str(path), online=False, style="default")
        verifier.verify()
        if not verifier.entries:
            errors.append(f"Unparsed bibliography: {path}")
        for entry in verifier.entries:
            key = entry["key"]
            if key in keys:
                errors.append(f"Duplicate key: {key}")
            keys[key] = entry
    return files, keys, cites, errors


def source_diff(old, new, scope):
    a, ka, ca, ea = sources(old)
    b, kb, cb, eb = sources(new)
    changes = {}
    for file in sorted(a.keys() | b.keys()):
        if a.get(file) != b.get(file):
            changes[file] = list(unified_diff(a.get(file, []), b.get(file, []), n=1, lineterm=""))
    return {"source_changes": changes, "source_gaps": ea + eb,
            "outside_scope": sorted(changes.keys() - set(scope)) if scope else [],
            "review_citations": sorted(k for k in ka.keys() | kb.keys() | ca.keys() | cb.keys()
                                       if ka.get(k) != kb.get(k) or ca.get(k) != cb.get(k))}


def pages(pdf):
    import fitz
    with fitz.open(pdf) as doc:
        for page in doc:
            yield plain(page.get_text())


def pdf_diff(old, new, preview=False):
    import fitz
    with fitz.open(old) as a, fitz.open(new) as b:
        words = [[(plain(w[4]), p.number + 1, w[:4]) for p in doc for w in p.get_text("words")] for doc in (a, b)]
        tokens = [[w[0] for w in rows] for rows in words]
        # Match across page breaks. Preserve both locations for unique moved passages.
        matcher = SequenceMatcher(None, *tokens, autojunk=True)
        events, changed = [], [defaultdict(list), defaultdict(list)]
        removed, added = defaultdict(list), defaultdict(list)
        for op, i, j, k, l in matcher.get_opcodes():
            if op == "equal":
                continue
            event = {"change": op}
            for side, (start, end) in enumerate(((i, j), (k, l))):
                rows = words[side][start:end]
                for _, page, box in rows:
                    changed[side][page].append(box)
                phrase = " ".join(t for t, _, _ in rows)
                event[("old", "new")[side]] = [sorted({r[1] for r in rows}), phrase[:240]]
                if len(rows) >= 4:
                    (removed, added)[side][phrase].append(len(events))
            events.append(event)
        for phrase in removed.keys() & added.keys():
            if len(removed[phrase]) == len(added[phrase]) == 1:
                i, j = removed[phrase][0], added[phrase][0]
                events[i]["possible_move_to"] = events[j]["new"][0]
                events[j]["possible_move_from"] = events[i]["old"][0]
        out = None
        if preview:
            Path("tmp").mkdir(exist_ok=True)
            out = Path(tempfile.mkdtemp(dir="tmp", prefix="revision-"))
        visual, gaps = [], []
        for n in range(max(len(a), len(b))):
            signatures = []
            for side, doc in enumerate((a, b)):
                if n >= len(doc):
                    signatures.append(None)
                    continue
                page = doc[n]
                if not page.get_text().strip():
                    gaps.append([side, n+1])
                pix = page.get_pixmap(dpi=96, annots=False)
                signatures.append((pix.width, pix.height, hashlib.sha256(pix.samples).digest()))
            if signatures[0] != signatures[1]:
                visual.append(n+1)
            for side, doc in enumerate((a, b)):
                if out and n < len(doc) and (n+1 in visual or n+1 in changed[side]):
                    page = doc[n]
                    for box in changed[side][n+1]:
                        page.draw_rect(box, color=None, fill=((1, .2, .2), (.1, .75, .3))[side], fill_opacity=.25)
                    page.get_pixmap(dpi=120, annots=False).save(out / f"{n+1}-{'old' if not side else 'new'}.png")
        return {"text_changes": events, "render_changed_pages": visual, "pages_without_text": gaps,
                "preview": str(out) if out else None}


def replies(pdf, response, notes, old=None):
    current = list(pages(pdf))
    previous = " ".join(pages(old)) if old else None
    # Recognize case IDs as headings, not incidental references in replies.
    heading = re.compile(r"^(?:#+\s*)?(R\d+-C\d+(?:[a-z]|\.\d+)?)(?=\s|[:：]|$)(.*)$", re.I)
    def sections(path):
        result = {}
        active = None
        for pos, line in load(path)[0]:
            match = heading.match(line)
            if match:
                active = match[1].upper()
                if active in result:
                    raise ValueError(f"Duplicate {active} in {path}")
                result[active] = []
                line = match[2].lstrip(" :：")
            if active and line:
                result[active].append((pos, line))
        if not result:
            raise ValueError(f"No explicit review IDs in {path}")
        return result

    response = Path(response)
    issues, answers = sections(Path(notes)), sections(response)
    registry_rows = None
    checks = {}
    for key in sorted(issues.keys() | answers.keys()):
        flags, found = [], []
        if key not in issues:
            flags.append("unknown issue")
        if not answers.get(key):
            flags.append("missing response")
        body = answers.get(key, [])
        refs = [int(n) for n in re.findall(r"(?:\bpage\s*|\bp\.\s*|第\s*(?=\d+\s*页))(\d+)(?!\d)", " ".join(line for _, line in body), re.I)]
        for _, excerpt in revised_excerpts(body, markdown=response.suffix.lower() != ".docx"):
            quote = plain(excerpt)
            hits = [i for i, text in enumerate(current, 1) for _ in range(text.count(quote))] if quote else []
            found.append(hits)
            if len(hits) != 1:
                flags.append("missing or ambiguous revised passage")
            elif previous is not None and quote in previous:
                flags.append("also present before revision")
        if not found:
            flags.append("no marked revision; verify explanation or pending work")
        if refs and set(refs) != {p for group in found for p in group}:
            flags.append("check page references")
        for _, line in issues.get(key, []):
            if line.startswith("Experiment:"):
                run = line.partition(":")[2].strip()
                registry = Path("experiments/registry/experiments.csv")
                if registry_rows is None:
                    registry_rows = defaultdict(list)
                    if registry.is_file():
                        with registry.open(encoding="utf-8-sig", newline="") as f:
                            for entry in csv.DictReader(f):
                                registry_rows[entry.get("experiment_id")].append(entry)
                rows = registry_rows[run]
                if not run or len(rows) != 1 or rows[0].get("status") != "COMPLETE":
                    flags.append(f"missing, duplicate or incomplete run: {run}")
                else:
                    row = rows[0]
                    path = Path(row.get("result_path") or "").resolve()
                    if (not path.is_relative_to(Path.cwd().resolve()) or not path.is_file() or
                            hashlib.sha256(path.read_bytes()).hexdigest() != row.get("result_sha256")):
                        flags.append(f"unverified run result: {run}")
            if line.startswith("Evidence:"):
                path = (Path.cwd().resolve() / line.partition(":")[2].strip()).resolve()
                if not path.is_relative_to(Path.cwd().resolve()) or not path.is_file() or not path.stat().st_size:
                    flags.append("missing evidence file")
        checks[key] = {"excerpt_pages": found, "review": flags}
    return checks


def workspace():
    """Stage editable paper and figure copies only, leaving the project untouched."""
    import os
    import shutil

    def skipped(folder, names):
        ignore = shutil.ignore_patterns("build", ".git", ".env*", "__pycache__", "*.pem", "*.key",
                                        "*.log", "*.aux", "*.synctex.gz", "*.fls", "*.fdb_latexmk")
        return set(ignore(folder, names)) | {
            n for n in names if (Path(folder) / n).is_symlink()
            or getattr(os.path, "isjunction", lambda _: False)(Path(folder) / n)}

    root = Path.cwd().resolve()
    if not (root / "paper").is_dir() or not (root / "tmp").resolve().is_relative_to(root):
        raise ValueError("Expected a local project with paper/ and local tmp/")
    (root / "tmp").mkdir(exist_ok=True)
    dest = Path(tempfile.mkdtemp(dir=root / "tmp", prefix="revise-"))
    for folder in ("paper", "results/figures"):
        src = root / folder
        if src.exists():
            if src.resolve() != src:
                raise ValueError(f"Expected local folder: {folder}")
            shutil.copytree(src, dest / folder, ignore=skipped)
    return {"copy": str(dest)}


def language(path):
    """Suggest prose checks without assigning authorship or rewriting scientific notation."""
    if path.suffix == ".tex":
        from tex_sources import TexSources, IGNORED, mask_example_or_comment
        source = TexSources(path)
        if source.errors:
            raise ValueError(str(source.errors))
        text = IGNORED.sub(mask_example_or_comment, source.text)
        rows = [(f"{p.name}:{n}", line) for (p, n), line in zip(source.locations, text.split("\n"))]
    else:
        rows = load(path)[0]
    findings, openings = [], defaultdict(list)
    for pos, line in rows:
        for m in re.finditer(r"[\u200b\u200c\u200d\u2060\ufeff\u00ad]", line):
            findings.append([pos, "invisible", f"U+{ord(m[0]):04X}", m.start()+1])
        prose = re.sub(r"\$[^$]*\$|\\(?:url|cite|ref|label)\{[^}]*\}|https?://\S+"," ", line)
        for token in re.findall(r"[A-Za-z\u0370-\u03ff\u0400-\u04ff\uff21-\uff5a]+", prose):
            if len(token) >= 4 and re.search("[A-Za-z]", token) and not token.isascii():
                findings.append([pos, "mixed script; inspect in context", token])
        for sentence in re.split(r"(?<=[.!?。！？])\s*", prose):
            sentence = sentence.strip()
            if len(sentence) < 22:
                continue
            start = re.match(r"(?:[A-Za-z]+\s+){3}[A-Za-z]+\b|[\u4e00-\u9fff]{7}", sentence)
            if start:
                openings[start[0].lower()].append(pos)
    return {"character_candidates": findings,
            "repeated_openings": {k: v for k, v in openings.items() if len(v) >= 3}}


def sync(args):
    """Run SyncTeX without a shell. Treat its coordinates as navigation hints only."""
    proc = subprocess.run(["synctex", *args], capture_output=True, encoding="utf-8",
                          errors="replace", timeout=15)
    if proc.returncode:
        raise ValueError(proc.stderr[:350] or "SyncTeX failed")
    return proc.stdout


def anchors(pdf, annotated=None, target=None):
    import fitz

    def forward(text, path):
        options = []
        for file, line in re.findall(r"^Input:(.+)\nLine:(\d+)", text, re.M):
            source = Path(file).resolve()
            if not source.is_relative_to(Path.cwd().resolve()) or not source.is_file() or source.suffix != ".tex":
                continue
            result = sync(["view", "-i", f"{line}:1:{source}", "-o", str(path)])
            pages = sorted({int(p) for p in re.findall(r"^Page:(\d+)", result, re.M)})
            options.append({"file": str(source.relative_to(Path.cwd().resolve())), "line": int(line), "pages": pages})
        return options

    results = []
    with fitz.open(pdf) as doc, fitz.open(annotated or pdf) as notes:
        if len(doc) != len(notes):
            raise ValueError("Annotated PDF differs in page count")
        for page in notes:
            marks = list(page.annots() or ())
            if not marks:
                continue
            n = page.number
            base = doc[n]
            differs = (page.rotation or page.cropbox.tl != fitz.Point(0, 0) or page.cropbox != base.cropbox
                       or page.rotation != base.rotation
                       or page.get_pixmap(annots=False).digest != base.get_pixmap(annots=False).digest)
            for mark in marks:
                row = {"page": n+1, "comment": mark.info.get("content"), "candidates": [], "status": "REVIEW"}
                results.append(row)
                if differs:
                    row["reason"] = "page differs or rotated"
                    continue
                area = mark.rect
                if mark.type[1] in {"Highlight", "Underline", "StrikeOut", "Squiggly"} and mark.vertices:
                    xs, ys = zip(*mark.vertices[:4])
                    area = fitz.Rect(min(xs), min(ys), max(xs), max(ys))
                x, y = (area.x0 + area.x1)/2, (area.y0 + area.y1)/2
                row["quote"] = plain(base.get_textbox(area))
                text = sync(["edit", "-o", f"{n+1}:{x}:{y}:{pdf}"])
                options = forward(text, pdf)
                row["candidates"] = options
                if (len(options) == 1 and options[0]["pages"] == [n+1] and row["quote"]
                        and mark.type[1] != "Text" and len(mark.vertices or []) <= 4):
                    row["status"] = "CANDIDATE"
    if not results:
        raise ValueError("No readable annotations")
    if target:
        updated = list(pages(target))
        original = " ".join(pages(pdf))
        for row in results:
            quote = row.get("quote", "")
            unique = len(quote) >= 8 and original.count(quote) == 1
            hits = [i for i, text in enumerate(updated, 1) for _ in range(text.count(quote))] if unique else []
            if len(hits) == 1:
                row["new_page"] = hits[0]
            else:
                row["status"] = "REVIEW"
    return results


# Inspect only the final engine log, so first-pass warnings cannot leak into the report.
TEX_ISSUES = {
    "error": r"^! |:\d+: (?:.{0,80}Error:|Undefined control sequence|Emergency stop)|Fatal error occurred",
    "unresolved": r"(?:Reference|Citation|Hyper reference)\b.*\bundefined|undefined (?:references|citations)",
    "duplicate": r"multiply[- ]defined|destination with the same identifier|duplicate destination|destination .* already used",
    "rerun": r"\brerun (?:to get|LaTeX|to resolve)|(?:Please|must) .*(?:\(re\))?run (?:BibTeX|Biber)|Label\(s\) may have changed",
    "glyph": r"^Missing character:",
}


def tex_log(path):
    lines = path.read_text(encoding="utf-8-sig", errors="replace").splitlines()
    header = re.compile(r"^This is (?:pdfTeX|XeTeX|Lua(?:HB)?TeX)(?:,|\s)")
    if not lines or not header.match(lines[0]) or any(header.match(s) for s in lines[1:]):
        raise ValueError("Expected one TeX engine log, not a combined transcript")
    findings = []
    for kind, pattern in TEX_ISSUES.items():
        match = re.compile(pattern, re.I).search
        for number, line in enumerate(lines, 1):
            if match(line):
                findings.append({"kind": kind, "line": number, "message": line.strip()})
    if not any(s.startswith("Output written on ") for s in lines):
        raise ValueError("No output record in the engine log. Check the build and log completeness.")
    return {"log": str(path), "findings": sorted(findings, key=lambda row: row["line"])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("tex-log").add_argument("log", type=Path)
    diff = sub.add_parser("diff")
    diff.add_argument("old", type=Path)
    diff.add_argument("new", type=Path)
    diff.add_argument("--sources", nargs=2, type=Path)
    diff.add_argument("--scope", nargs="+", help="Expected source paths relative to the two main files")
    diff.add_argument("--preview", action="store_true")
    reply = sub.add_parser("reply")
    reply.add_argument("pdf", type=Path)
    reply.add_argument("response", type=Path)
    reply.add_argument("--notes", type=Path, default=Path("paper/review_notes.md"))
    reply.add_argument("--old", type=Path)
    sub.add_parser("stage")
    lang = sub.add_parser("text")
    lang.add_argument("source", type=Path)
    anchors_cmd = sub.add_parser("anchors")
    anchors_cmd.add_argument("pdf", type=Path)
    anchors_cmd.add_argument("--annotated", type=Path)
    anchors_cmd.add_argument("--target", type=Path)
    args = parser.parse_args()
    if args.cmd == "tex-log":
        report = tex_log(args.log)
        review = bool(report["findings"])
    elif args.cmd == "diff":
        if args.old.samefile(args.new) or (args.scope and not args.sources):
            parser.error("Need distinct PDFs and source files for scope checks")
        report = pdf_diff(args.old, args.new, args.preview)
        if args.sources:
            report.update(source_diff(*args.sources, args.scope))
        review = any(report.get(k) for k in ("outside_scope", "source_gaps", "pages_without_text"))
    elif args.cmd == "stage":
        report = workspace()
        review = False
    elif args.cmd == "text":
        report = language(args.source)
        review = any(report.values())
    elif args.cmd == "anchors":
        report = anchors(args.pdf, args.annotated, args.target)
        review = any(item["status"] == "REVIEW" for item in report)
    else:
        report = replies(args.pdf, args.response, args.notes, args.old)
        review = any(item["review"] for item in report.values())
    print(json.dumps(report, ensure_ascii=False, indent=2, default=str))
    return 1 if review else 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, OSError, ImportError, RuntimeError, subprocess.TimeoutExpired) as exc:
        print(f"UNKNOWN: {exc}")
        raise SystemExit(2)
