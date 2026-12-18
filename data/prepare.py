"""Validate a UTF-8 CSV/TSV input, optionally selecting columns into a new CSV."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import tempfile


def fingerprint(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def check_path(root, name, area):
    """Use one explicit, project-relative path. No shared or redirected destinations."""
    path = Path(name)
    if (path.anchor or ".." in path.parts or path.parts[:2] != ("data", area)
            or len(path.parts) < 3):
        raise ValueError(f"Expected a path under data/{area}/")
    current = root
    for part in path.parts:
        if (re.search(r'[<>:"/\\|?*\x00-\x1f]', part) or part.endswith((" ", "."))
                or re.fullmatch(r"(?:con|prn|aux|nul|com\d|lpt\d)", part.split(".")[0], re.I)):
            raise ValueError("Invalid filename component")
        current /= part
        try:
            info = current.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError("Linked paths require a project-specific preparation script")
    return current


def prepare(root, source, output=None, columns=None):
    path = check_path(root, source, "raw")
    if path.suffix.lower() not in (".csv", ".tsv") or not path.is_file():
        raise ValueError("Provide an existing CSV or TSV file")
    dest = check_path(root, output, "derived") if output else None
    if dest and (dest.suffix.lower() != ".csv" or dest.exists()):
        raise ValueError("Choose an unused CSV output name under data/derived/")
    digest = fingerprint(path)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.reader(stream, delimiter="\t" if path.suffix.lower() == ".tsv" else ",", strict=True)
        header = next(rows, [])
        if not header or any(not h.strip() for h in header) or len(set(header)) != len(header):
            raise ValueError("Expected unique, nonempty column names")
        names = columns or header
        if len(set(names)) != len(names) or set(names) - set(header):
            raise ValueError("Unknown or duplicate selected columns")
        idx = [header.index(name) for name in names]
        empty = dict.fromkeys(names, 0)
        count = 0
        if dest:
            dest.parent.mkdir(parents=True, exist_ok=True)
        staged = None
        try:
            if dest:
                staged = tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="",
                                                     dir=dest.parent, delete=False)
                writer = csv.writer(staged)
                writer.writerow(names)
            for row in rows:
                if len(row) != len(header):
                    raise ValueError(f"Wrong number of fields near line {rows.line_num}")
                count += 1
                selected = [row[i] for i in idx]
                for key, value in zip(names, selected):
                    empty[key] += int(not value.strip())
                if dest:
                    writer.writerow(selected)
            if not count or fingerprint(path) != digest:
                raise ValueError("Empty or changing input")
            report = {"source": str(source), "input_sha256": digest, "rows": count,
                      "columns": names, "blank_cells": empty, "output": str(output) if dest else None}
            if dest:
                staged.close()
                temp = Path(staged.name)
                report["output_sha256"] = fingerprint(temp)
                # Publish only a complete file and never replace another run's result.
                if os.name == "nt":
                    temp.rename(dest)
                else:
                    dest.hardlink_to(temp)
            return report
        finally:
            if staged is not None:
                staged.close()
                Path(staged.name).unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", help="Project-relative data/raw/... CSV or TSV")
    parser.add_argument("--columns", nargs="+", help="Select these columns in order")
    parser.add_argument("--output", help="New data/derived/... CSV. Omit for a read-only check.")
    args = parser.parse_args()
    try:
        report = prepare(Path(__file__).resolve().parents[1], args.source, args.output, args.columns)
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    sys.exit(main())
