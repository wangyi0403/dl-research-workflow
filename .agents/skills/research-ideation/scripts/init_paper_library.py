"""Initialize a separate local reference library for one paper in a research project."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import stat

MARKER = ".paper-library"


def local_stat(path: Path):
    """Check an entry without following redirects, including dangling Windows junctions."""
    try:
        info = path.lstat()
    except FileNotFoundError:
        return None
    if (stat.S_ISLNK(info.st_mode)
            or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
            or (stat.S_ISREG(info.st_mode) and info.st_nlink > 1)):
        raise ValueError(f"Linked entries are not allowed: {path}")
    return info


def project_root(project: Path) -> Path:
    root = Path(os.path.abspath(project))
    if root.drive.startswith("\\\\"):
        raise ValueError("Use a local project directory.")
    for component in (*reversed(root.parents), root):
        local_stat(component)
    root = root.resolve(strict=True)
    for name in ("AGENTS.md", "skill-manifest.json"):
        entry = local_stat(root / name)
        if not entry or not stat.S_ISREG(entry.st_mode):
            raise ValueError("Use an initialized research project with AGENTS.md and skill-manifest.json.")
    return root


def check_name(name: str) -> None:
    """Use the same filename restrictions on Windows and POSIX."""
    stem = name.split(".", 1)[0].rstrip()
    if (not name or name.endswith((" ", ".")) or re.search(r'[<>:"/\\|?*\x00-\x1f]', name)
            or re.fullmatch(r"CON|PRN|AUX|NUL|CONIN\$|CONOUT\$|(?:COM|LPT)[0-9¹²³]", stem, re.I)):
        raise ValueError("Use a plain, non-reserved filename without directory components.")


def validate_paper_id(paper_id: str) -> str:
    check_name(paper_id)
    if not re.fullmatch(r"[^\W_][\w.-]{0,63}", paper_id):
        raise ValueError("Use a paper ID starting with a letter or digit, up to 64 letters, digits, dots, underscores or hyphens.")
    return paper_id


def local_directory(root: Path, *parts: str) -> Path:
    """Check each component below a trusted project root before looking inside it."""
    path = root
    for part in parts:
        check_name(part)
        path = path / part
        info = local_stat(path)
        if info and not stat.S_ISDIR(info.st_mode):
            raise ValueError(f"Expected a directory: {path}")
    return path


def marked(path: Path) -> bool:
    info = local_stat(path / MARKER)
    if info and (not stat.S_ISREG(info.st_mode) or info.st_size):
        raise ValueError(f"Expected an empty regular marker: {path / MARKER}")
    return info is not None


def library_path(root: Path, paper_id: str | None = None) -> Path:
    """Select a marked sublibrary or the project-level literature directory."""
    if paper_id is not None:
        path = local_directory(root, "literature", validate_paper_id(paper_id))
        if not marked(path):
            raise ValueError("Initialize this paper ID with init_paper_library.py first.")
        return path
    base = local_directory(root, "literature")
    if base.exists():
        for child in base.iterdir():
            if stat.S_ISREG(child.lstat().st_mode):
                continue
            if child.name.casefold() == "_shared" or marked(local_directory(base, child.name)):
                raise ValueError("Select an initialized --paper-id in this multi-paper project.")
    return base


def initialize(project: Path, paper_id: str, *, dry_run: bool = False) -> dict:
    root = project_root(project)
    path = local_directory(root, "literature", validate_paper_id(paper_id))
    if marked(path):
        status = "reused"
    elif path.exists() and any(path.iterdir()):
        raise ValueError(f"Refusing to adopt a nonempty, unmarked directory: {path}")
    elif dry_run:
        status = "planned"
    else:
        path.mkdir(parents=True, exist_ok=True)
        local_directory(root, "literature", paper_id)
        with (path / MARKER).open("xb"):
            pass
        status = "created"
    return {"paper_id": paper_id, "library": str(path), "status": status}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--paper-id", required=True, help="One stable identifier, e.g. P01 or 论文一")
    parser.add_argument("--dry-run", action="store_true", help="Validate and print the plan without writing files.")
    args = parser.parse_args()
    try:
        print(json.dumps(initialize(args.project, args.paper_id, dry_run=args.dry_run), ensure_ascii=False))
    except (ValueError, OSError) as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
