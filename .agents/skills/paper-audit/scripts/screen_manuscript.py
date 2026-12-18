"""Read-only citation screening and revision comparison for DOCX and Markdown."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from difflib import SequenceMatcher
import json
from pathlib import Path
import re
import sys
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
HEAD = re.compile(r"(?:#{1,6}\s*)?(?:\d+[.、]?\s*)?(?:references|bibliography|参考文献)\s*[:：]?", re.I)
END = re.compile(r"(?:#{1,6}\s+.+|(?:appendix|supplementary (?:materials?|information)|附录|致谢|acknowledg[e]?ments?)\b.*)", re.I)
NUM = re.compile(r"^\s*(?:\[(\d+)\]|(\d+)[.)、])\s*")
CITE = re.compile(r"(?<!!)\[(\d+(?:\s*[,，;；\-–—]\s*\d+)*)\](?!\()")
SURNAME = r"[^\W\d_]+(?:[-'’][^\W\d_]+)*"
YEAR = r"(?:19|20)\d{2}[a-z]?"
AUTHOR = re.compile(rf"^({SURNAME})(?=[\s,，.]).*?\b({YEAR})\b", re.I)
PAREN = re.compile(r"[（(]([^()（）]*?(?:19|20)\d\d[^()（）]*)[）)]")
KEY = re.compile(rf"^({SURNAME})(?:\s+et\s+al\.?|等)?[\s,，]+({YEAR})$", re.I)
NARRATIVE = re.compile(rf"\b({SURNAME})(?:\s+et\s+al\.?|等)?\s*[(（]({YEAR})[)）]", re.I)
QUOTE = re.compile(r"^(?:#{1,6}\s*)?(?:revised(?: text| passage)?|修改后(?:原文|正文)?|修订后(?:原文|正文)?)\s*[:：]\s*(.*)$", re.I)


def norm(text):
    return " ".join(text.split())


def load(path):
    """Return paragraph/line locations and explicitly limited Word coverage."""
    if path.suffix.lower() in {".md", ".markdown", ".txt"}:
        lines = path.read_text(encoding="utf-8-sig").splitlines()
        return [(i, norm(s)) for i, s in enumerate(lines, 1) if s.strip()], {}
    if path.suffix.lower() != ".docx":
        raise ValueError(f"Expected DOCX or Markdown: {path.name}")
    with ZipFile(path) as doc:
        part = doc.getinfo("word/document.xml")
        if part.file_size > 32 * 1024 * 1024:
            raise ValueError("Word main part exceeds the 32 MiB screening limit")
        raw = doc.read(part)
        if b"<!DOCTYPE" in raw or b"<!ENTITY" in raw:
            raise ValueError("Unsupported XML declarations")
        root = ET.fromstring(raw)
        body = root.find(W + "body")
        if body is None:
            raise ValueError("Unsupported Word body namespace")
        counts = Counter(node.tag for node in body.iter())
        flags = {
            "tracked_elements": sum(counts[W + k] for k in (
                "ins", "del", "moveFrom", "moveTo", "pPrChange", "rPrChange", "tblPrChange", "sectPrChange")),
            "comments_present": "word/comments.xml" in doc.namelist() or bool(counts[W + "commentReference"]),
            "separate_parts": [name for name in doc.namelist()
                               if re.fullmatch(r"word/(?:header\d+|footer\d+|footnotes|endnotes)\.xml", name)],
            "numbered_paragraphs": counts[W + "numPr"],
            "fields": counts[W + "fldSimple"] + counts[W + "instrText"],
            "drawings": counts[W + "drawing"] + counts[W + "pict"],
            "math": sum(count for key, count in counts.items() if key.endswith("}oMath")),
        }
        # Suppress deleted content and moved-from text. Text boxes are outside this comparison.
        for parent in list(body.iter()):
            for child in list(parent):
                if child.tag in {W + k for k in ("del", "moveFrom", "drawing", "pict", "txbxContent")}:
                    parent.remove(child)
        lines = []
        for i, para in enumerate(body.iter(W + "p"), 1):
            text = norm("".join((n.text or "") if n.tag == W + "t" else " "
                                for n in para.iter() if n.tag in {W+"t", W+"tab", W+"br", W+"cr"}))
            if text:
                lines.append((i, text))
        return lines, flags


def markdown_prose(lines):
    """Exclude fenced and inline code without changing source line numbers."""
    fence = ""
    for pos, text in lines:
        if fence:
            if text.startswith(fence) and not text.lstrip(fence[0]).strip():
                fence = ""
            continue
        match = re.match(r"^(`{3,}|~{3,})", text)
        if match:
            fence = match[1]
            continue
        yield pos, re.sub(r"(`+).+?\1", " ", text)


def citation_report(lines):
    """Look up explicit numeric labels or simple author-year keys. Never certify evidence."""
    headings = [j for j, (_, s) in enumerate(lines) if HEAD.fullmatch(s.strip("*_ "))]
    if len(headings) != 1:
        return {"status": "NOT_CHECKED", "reason": "Expected one standalone references heading"}
    start = headings[0]
    end = next((j for j in range(start+1, len(lines)) if END.fullmatch(lines[j][1])), len(lines))
    refs = lines[start+1:end]
    if not refs:
        return {"status": "NOT_CHECKED", "reason": "Empty reference section"}
    numeric = any(NUM.match(s) for _, s in refs)
    entries = defaultdict(list)
    cited = defaultdict(list)
    unresolved = set()
    for pos, s in refs:
        match = (NUM if numeric else AUTHOR).match(s)
        if not match:
            unresolved.add(pos)
            continue
        key = str(int(match[1] or match[2])) if numeric else f"{match[1].casefold()} {match[2].lower()}"
        entries[key].append(pos)
    for pos, s in lines[:start] + lines[end:]:
        if re.search(r"(?<![\w@])@[-\w]+|\[\d+\]\(", s):
            unresolved.add(pos)
        if numeric:
            for group in CITE.findall(s):
                for item in re.split(r"[,，;；]", group):
                    bounds = [int(v) for v in re.split("[-–—]", item)]
                    if len(bounds) > 2 or not 0 <= bounds[-1] - bounds[0] <= 500:
                        unresolved.add(pos)
                        continue
                    for n in range(bounds[0], bounds[-1] + 1):
                        cited[str(n)].append(pos)
            if (any(re.search(r"[^\W\d_]{2,}", g) for g in PAREN.findall(s))
                    or re.search(r"\b[A-Z][a-z-]+(?: et al\.)?\s*\((?:19|20)\d{2}[a-z]?\)", s)):
                unresolved.add(pos)
        else:
            for match in NARRATIVE.finditer(s):
                # Do not attribute a multi-author narrative citation to the last author.
                if re.search(rf"\b{SURNAME}\s+(?:and|&)\s+$", s[:match.start()], re.I):
                    unresolved.add(pos)
                    continue
                cited[f"{match[1].casefold()} {match[2].lower()}"].append(pos)
            for group in PAREN.findall(s):
                if re.fullmatch(YEAR, group, re.I):
                    continue
                for item in re.split("[;；]", group):
                    match = KEY.fullmatch(item.strip())
                    if match:
                        cited[f"{match[1].casefold()} {match[2].lower()}"].append(pos)
                    else:
                        unresolved.add(pos)
            if CITE.search(s):
                unresolved.add(pos)
    report = {
        "style": "numeric" if numeric else "first-author-year",
        "entries": sum(map(len, entries.values())), "mentions": sum(map(len, cited.values())),
        "unparsed_locations": sorted(unresolved),
        "unmatched_citations": {k: v for k, v in cited.items() if k not in entries},
        "possibly_uncited": {k: v for k, v in entries.items() if k not in cited},
        "ambiguous_entries": {k: v for k, v in entries.items() if len(v) > 1},
    }
    if not entries or not cited:
        report.update(status="NOT_CHECKED", reason="No usable entries or no recognized in-text citations")
    else:
        report["status"] = "REVIEW" if any(report[k] for k in (
            "unparsed_locations", "unmatched_citations", "possibly_uncited", "ambiguous_entries")) else "SCREENED"
    return report


def compare_text(clean, tracked):
    left, right = ([s for _, s in doc] for doc in (clean, tracked))
    if not left or not right:
        return {"status": "NOT_CHECKED", "reason": "No comparable text"}
    changes = []
    if left != right:
        for tag, a, b, c, d in SequenceMatcher(None, left, right).get_opcodes():
            if tag != "equal":
                changes.append({"clean": [pos for pos, _ in clean[a:b]],
                                "tracked": [pos for pos, _ in tracked[c:d]]})
    return {"status": "REVIEW" if changes else "SCREENED", "different_locations": changes}


def revised_excerpts(response, *, markdown=False):
    """Share marked quote boundaries across source and rendered reply checks."""
    for i, (pos, s) in enumerate(response):
        match = QUOTE.fullmatch(s.replace("**", "").replace("__", "").strip("* "))
        if not match:
            continue
        text = match[1].strip("* ")
        if markdown:
            last = pos
            for next_pos, line in response[i+1:]:
                normalized = line.replace("**", "").replace("__", "").strip("* ")
                if (next_pos != last + 1 or QUOTE.match(normalized) or line.startswith("#")
                        or re.match(r"^(?:Page\s*[:：]?\s*\d+|第\s*\d+\s*页|R\d+-C\d+\b)", normalized, re.I)):
                    break
                text = norm(text + " " + line)
                last = next_pos
        elif not text and i + 1 < len(response) and not QUOTE.match(response[i+1][1]):
            text = response[i+1][1]
        text = text.strip('“”" ')
        yield pos, text


def compare_response(clean, response, *, markdown=False):
    body = norm(" ".join(s for _, s in clean))
    quotes = [{"response_location": pos, "found": bool(text) and text in body}
              for pos, text in revised_excerpts(response, markdown=markdown)]
    return {"status": "NOT_CHECKED" if not quotes else
            ("SCREENED" if all(q["found"] for q in quotes) else "REVIEW"), "excerpts": quotes}


def screen(clean_path, tracked=None, response=None):
    clean, flags = load(clean_path)
    prose = clean if flags else list(markdown_prose(clean))
    report = {
        "scope": "Main text only. Positions are Word paragraphs or text lines. Check fields, figures, equations, "
                 "notes, repaired claims, author-year ambiguity and rendered output separately.",
        "clean": flags, "citations": citation_report(prose),
    }
    if tracked:
        if tracked.samefile(clean_path) or tracked.suffix.lower() != ".docx":
            raise ValueError("Supply a separate tracked DOCX")
        revision, report["tracked"] = load(tracked)
        report["comparison"] = compare_text(clean, revision)
    if response:
        if response.samefile(clean_path) or (tracked and response.samefile(tracked)):
            raise ValueError("Supply a separate response")
        letter, report["response"] = load(response)
        report["reply_excerpts"] = compare_response(clean, letter, markdown=not report["response"])
    gaps = [k for k, v in report.items() if isinstance(v, dict) and v.get("status") in {"REVIEW", "NOT_CHECKED"}]
    if tracked and not report["tracked"]["tracked_elements"]:
        gaps.append("no_tracked_elements")
    if flags.get("tracked_elements") or flags.get("comments_present"):
        gaps.append("clean_markup")
    report["needs_review"] = gaps
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clean", type=Path)
    parser.add_argument("--tracked", type=Path)
    parser.add_argument("--response", type=Path)
    args = parser.parse_args()
    try:
        report = screen(args.clean, args.tracked, args.response)
    except (OSError, ValueError, KeyError, ET.ParseError, BadZipFile) as exc:
        print(json.dumps({"status": "ERROR", "error": str(exc)}, ensure_ascii=False))
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return int(bool(report["needs_review"]))


if __name__ == "__main__":
    sys.exit(main())
