"""Verify one exact browser-saved PDF offline. Add --confirm-copy to archive it."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import io
import json
import os
from pathlib import Path
import re
import stat
import unicodedata
from urllib.parse import unquote, urlsplit

from init_paper_library import check_name, library_path, local_directory, local_stat, project_root


def output_paths(project: Path, filename: str, paper_id: str | None, *, root_library: bool = False) -> tuple[Path, Path, Path]:
    root = project_root(project)
    check_name(filename)
    if not filename.lower().endswith('.pdf') or not filename[:-4].strip():
        raise ValueError('Use a plain PDF filename without directory components.')
    if paper_id is None and not root_library:
        # Existing papers must never be silently split across two locations.
        previous = local_directory(root, "data", "literature")
        if previous.exists() and any(item.name != ".gitkeep" for item in previous.iterdir()):
            raise ValueError(
                f"Existing collection at {previous}. Read it in place. "
                "Explicitly select --root-library to save under literature/ or --paper-id for a marked paper."
            )
    destination = library_path(root, paper_id) / filename
    manifest = destination.with_suffix('.provenance.json')
    for item in (destination, manifest):
        info = local_stat(item)
        if info and not stat.S_ISREG(info.st_mode):
            raise ValueError(f'Expected a regular file: {item}')
    parts = ('tmp', 'literature') if paper_id is None else ('tmp', 'literature', paper_id)
    return destination, manifest, local_directory(root, *parts)


def normalize(value: str) -> str:
    return re.sub(r'[^\w]+', '', unicodedata.normalize('NFKC', value).casefold())


def inspect_bytes(data: bytes, title: str, author: str) -> dict:
    """Match only the article's own title block. Reading and claim support are separate."""
    if not data[:1024].lstrip().startswith(b'%PDF-') or b'%%EOF' not in data[-1024:]:
        raise ValueError("Missing PDF signature or end marker. Check for an HTML page or incomplete file.")
    try:
        from pypdf import PdfReader
    except ImportError as exc:
        raise ValueError("Use a runtime with pypdf or verify the document manually.") from exc
    try:
        reader = PdfReader(io.BytesIO(data))
        if reader.is_encrypted or not reader.pages:
            raise ValueError("Encrypted or empty PDF.")
        count = len(reader.pages)
        first = reader.pages[0].extract_text() or ""
        reader.pages[-1].mediabox
    except Exception as exc:
        raise ValueError("PDF parse failed. Inspect the exact file manually.") from exc
    heading = re.search(r"(?im)^\s*(?:abstract|references|bibliography|摘要|参考文献)\b", first)
    block = (first[:heading.start()] if heading else first).splitlines()[:40]
    primary = normalize(" ".join(block))
    if not all(normalize(item) and normalize(item) in primary for item in (title, author)):
        raise ValueError("First-page title or author not matched. Review the version and first page visually.")
    return {"pages": count, "identity_status": "first-page-title-author-match",
            "identity_page": 1, "expected_title": title, "expected_author": author,
            "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}


def inspect_pdf(path: Path, title: str, author: str) -> dict:
    return inspect_bytes(path.read_bytes(), title, author)


def read_source(source: Path) -> bytes:
    """Only inspect an explicitly supplied local file, never a browser profile or download directory."""
    path = Path(os.path.abspath(source))
    if path.drive.startswith("\\\\") or path.suffix.lower() != ".pdf":
        raise ValueError("Specify one completed local PDF.")
    check_name(path.name)
    for parent in path.parents:
        local_stat(parent)
    info = local_stat(path)
    if not info or not stat.S_ISREG(info.st_mode):
        raise ValueError("Source must be an existing, unlinked regular file.")
    limit = 100 * 1024 * 1024
    if not 0 < info.st_size <= limit:
        raise ValueError("The file must be nonempty and no larger than 100 MiB.")
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
        current = os.fstat(stream.fileno())
    if (len(data) != info.st_size or current.st_mtime_ns != info.st_mtime_ns
            or not os.path.samestat(info, current)):
        raise ValueError("Source changed. Wait for browser completion and check the exact file again.")
    return data


def archive(args) -> dict:
    url = urlsplit(args.article_url)
    if (url.scheme != "https" or not url.hostname or url.username is not None
            or url.password is not None or url.query or url.fragment or "\\" in args.article_url):
        raise ValueError("Use a public HTTPS DOI or article landing page without credentials, query or fragment.")
    if not args.identifier.strip() or not args.version.strip():
        raise ValueError("Provide the independently verified identifier and version.")
    if url.hostname.casefold() == "doi.org" and unquote(url.path[1:]).casefold() != args.identifier.casefold():
        raise ValueError("DOI landing page and supplied identifier disagree.")
    location = (args.project, args.filename, args.paper_id)
    destination, manifest, _ = output_paths(*location, root_library=args.root_library)
    payload = read_source(args.source)
    checked = inspect_bytes(payload, args.title, args.author)
    record = {"identifier": args.identifier, "article_url": args.article_url,
              "version": args.version, "access_basis": "browser-save",
              "file": str(destination), "checked_at": datetime.now(timezone.utc).isoformat(),
              "access_status": "saved-unverified", "reading_status": "not-read", **checked}
    if args.paper_id:
        record["paper_id"] = args.paper_id
    if destination.exists() or manifest.exists():
        if (destination.is_file() and manifest.is_file()
                and hashlib.sha256(destination.read_bytes()).hexdigest() == record["sha256"]):
            previous = json.loads(manifest.read_text(encoding="utf-8"))
            fields = ("sha256", "identifier", "version", "paper_id", "article_url")
            if isinstance(previous, dict) and all(previous.get(k) == record.get(k) for k in fields):
                return {"action": "reused", "file": str(destination), "sha256": record["sha256"]}
        raise ValueError("A destination or sidecar already exists. Inspect it without overwriting.")
    if not args.confirm_copy:
        return {"action": "preview", "destination": str(destination), **checked}
    if args.paper_id is None:
        destination.parent.mkdir(parents=True, exist_ok=True)
    if output_paths(*location, root_library=args.root_library)[:2] != (destination, manifest):
        raise ValueError("Target changed during verification.")
    with destination.open("xb") as stream:
        stream.write(payload)
    if hashlib.sha256(destination.read_bytes()).hexdigest() != record["sha256"]:
        raise ValueError("Archive digest mismatch. Inspect the incomplete archive without overwriting.")
    with manifest.open("x", encoding="utf-8") as stream:
        json.dump(record, stream, ensure_ascii=False, indent=2)
    return {"action": "copied", **record}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--source", type=Path, required=True)
    for name in ("identifier", "title", "author", "version", "article-url", "filename"):
        parser.add_argument("--" + name, required=True)
    library = parser.add_mutually_exclusive_group()
    library.add_argument("--paper-id")
    library.add_argument("--root-library", action="store_true")
    parser.add_argument("--confirm-copy", action="store_true")
    try:
        print(json.dumps(archive(parser.parse_args()), ensure_ascii=True))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
