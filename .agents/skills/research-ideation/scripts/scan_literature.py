"""Read-only byte inventory. Hash matches do not establish identity or reading status."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import zipfile

FORMATS = {".pdf", ".md", ".markdown", ".docx", ".doc", ".tex", ".txt", ".rtf", ".odt", ".epub"}
SHA = re.compile(r"(?i)(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])")


def excluded(path: Path, info: os.stat_result) -> bool:
    attrs = getattr(info, "st_file_attributes", 0)
    return (path.name.startswith((".", "~$")) or stat.S_ISLNK(info.st_mode)
            or bool(attrs & (stat.FILE_ATTRIBUTE_REPARSE_POINT | stat.FILE_ATTRIBUTE_HIDDEN))
            or (stat.S_ISREG(info.st_mode) and info.st_nlink > 1))


def checked(path: Path) -> Path:
    path = Path(os.path.abspath(path))
    if path.drive.startswith("\\\\"):
        raise ValueError("Choose a local path.")
    for item in (*reversed(path.parents), path):
        if item.name and excluded(item, item.lstat()):
            raise ValueError("Hidden paths and links are excluded.")
    return path


def evidence_ids(report: Path | None) -> dict[str, set[str]]:
    """Match only the acquisition table's hash column, never text elsewhere."""
    index = {}
    if report is None:
        return index
    if not report.is_file() or report.suffix.lower() not in {".md", ".markdown"}:
        raise ValueError("Use an explicit Markdown evidence report.")
    column = None
    fence = None
    for raw in report.read_text(encoding="utf-8-sig").splitlines():
        line = raw.strip()
        if line.startswith(("```", "~~~")):
            if fence is None or line.startswith(fence):
                fence = None if fence else line[:3]
        if fence or not line.startswith("|"):
            column = None
            continue
        cells = [c.strip().strip("`*") for c in re.split(r"(?<!\\)\|", line.strip("|"))]
        if cells[0].casefold() == "evidence id":
            column = next((i for i, h in enumerate(cells) if re.search(r"SHA-?256", h, re.I)), None)
        elif column is not None and len(cells) > column and cells[0]:
            for value in SHA.findall(cells[column]):
                index.setdefault(value.lower(), set()).add(cells[0])
    return index


def candidates(root: Path, issues: list):
    if not root.is_dir():
        if not root.is_file() or root.suffix.lower() not in FORMATS:
            raise ValueError("Expected a local literature folder or supported file.")
        yield root
        return
    if "_shared" in {p.casefold() for p in root.parts}:
        raise ValueError("Select a specific shared file by Evidence ID, not a shared directory.")
    pending = [root]
    while pending:
        folder = pending.pop()
        try:
            children = sorted(checked(folder).iterdir())
        except OSError as exc:
            issues.append({"path": folder.relative_to(root).as_posix(), "reason": type(exc).__name__})
            continue
        if folder != root and folder / ".paper-library" in children:
            raise ValueError("Multiple libraries: select one paper directory explicitly.")
        for path in children:
            try:
                info = path.lstat()
                if excluded(path, info):
                    continue
                if stat.S_ISDIR(info.st_mode):
                    if path.name.casefold() == "_shared":
                        raise ValueError("Multiple libraries: select one paper directory explicitly.")
                    pending.append(path)
                elif stat.S_ISREG(info.st_mode) and path.suffix.lower() in FORMATS:
                    yield path
            except OSError as exc:
                issues.append({"path": path.relative_to(root).as_posix(), "reason": type(exc).__name__})


def fingerprint(path: Path):
    digest = hashlib.sha256()
    issue = None
    with checked(path).open("rb") as stream:
        before = os.fstat(stream.fileno())
        block = stream.read(1024)
        if not block:
            issue = "empty_file"
        elif path.suffix.lower() == ".pdf" and b"%PDF-" not in block:
            issue = "missing_pdf_header"
        digest.update(block)
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
        if issue is None and path.suffix.lower() in {".docx", ".odt", ".epub"}:
            if not zipfile.is_zipfile(stream):
                issue = "unsupported_container"
        after = os.fstat(stream.fileno())
    if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
        raise OSError("File changed during scan")
    return digest.hexdigest(), after.st_size, issue


def scan(location: Path, evidence: Path | None = None, paper_id: str | None = None) -> dict:
    root = checked(location)
    report = checked(evidence) if evidence else None
    index = evidence_ids(report)
    groups, issues = {}, []
    base = root if root.is_dir() else root.parent
    # A shared file can support different claims for different manuscripts.
    owner = next((d.name for d in (base, *base.parents) if (d / ".paper-library").is_file()), None)
    if owner is not None and paper_id is not None and owner != paper_id:
        raise ValueError("Paper ID differs from the selected library.")
    scope = owner or paper_id
    if not scope and "_shared" in {part.casefold() for part in base.parts}:
        index = {}
    # Check library boundaries before opening any candidate.
    files = list(candidates(root, issues))
    for path in files:
        if path == report:
            continue
        relative = path.relative_to(base).as_posix()
        try:
            digest, size, issue = fingerprint(path)
        except OSError as exc:
            issues.append({"path": relative, "reason": type(exc).__name__})
            continue
        if issue:
            issues.append({"path": relative, "reason": issue})
        ids = sorted(key for key in index.get(digest, ()) if not scope or key.startswith(scope + ":"))
        group = groups.setdefault(digest, {"sha256": digest, "paths": [], "bytes": size,
                                          "evidence_ids": ids, "status": "seen" if ids else "pending"})
        group["paths"].append(relative)
    return {"paper_id": scope, "groups": list(groups.values()), "issues": issues}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("location", type=Path, help="One local folder or a specific file")
    parser.add_argument("--evidence", type=Path, help="Existing docs/03_idea_report.md")
    parser.add_argument("--paper-id", help="Scope evidence IDs for a shared file or an existing local collection")
    args = parser.parse_args()
    try:
        print(json.dumps(scan(args.location, args.evidence, args.paper_id), ensure_ascii=True))
    except (OSError, ValueError) as error:
        parser.error(str(error))
