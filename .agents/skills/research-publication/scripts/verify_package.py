#!/usr/bin/env python3
"""Create or verify an inventory of the files in a local release candidate."""

import argparse
import hashlib
import json
import os
import stat
import sys
from pathlib import Path

MANIFEST = "release-checksums.json"


def _raise_walk_error(error):
    raise error


def _files(root):
    for directory, subdirs, names in os.walk(root, onerror=_raise_walk_error):
        for name in (*subdirs, *names):
            path = Path(directory) / name
            metadata = path.lstat()
            reparse = getattr(metadata, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
            if stat.S_ISLNK(metadata.st_mode) or reparse:
                raise ValueError(f"Replace linked paths with packaged files: {path.relative_to(root)}")
            if stat.S_ISDIR(metadata.st_mode):
                continue
            if not stat.S_ISREG(metadata.st_mode):
                raise ValueError(f"Expected a regular file: {path.relative_to(root)}")
            if path != root / MANIFEST:
                yield path


def _snapshot(root):
    files = {}
    for path in sorted(_files(root)):
        with path.open("rb") as stream:
            digest = hashlib.sha256()
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
        files[path.relative_to(root).as_posix()] = digest.hexdigest()
    if not files:
        raise ValueError("The package contains no files to verify.")
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="Local staging directory or its relocated copy")
    parser.add_argument("--write", action="store_true", help=f"Create {MANIFEST} in the staging directory")
    args = parser.parse_args()

    try:
        root = args.directory.resolve(strict=True)
        if not root.is_dir():
            raise ValueError("The package path must be a directory.")
        manifest = root / MANIFEST
        current = _snapshot(root)
        if args.write:
            payload = json.dumps(current, ensure_ascii=False, indent=2) + "\n"
            with manifest.open("x", encoding="utf-8", newline="\n") as stream:
                stream.write(payload)
            print(f"Wrote {MANIFEST} for {len(current)} package files.")
            return 0

        declared = json.loads(manifest.read_text(encoding="utf-8"))
        if not isinstance(declared, dict) or not declared:
            raise ValueError(f"{MANIFEST} must contain the release candidate file inventory.")
        missing = declared.keys() - current.keys()
        extra = current.keys() - declared.keys()
        changed = {name for name in current.keys() & declared.keys() if current[name] != declared[name]}
        for label, paths in (("missing", missing), ("extra", extra), ("changed", changed)):
            for name in sorted(paths):
                print(f"{label}: {name}")
        if missing or extra or changed:
            return 1
        print(f"Package inventory and SHA-256 verified for {len(current)} files.")
        return 0
    except (OSError, ValueError) as error:
        print(f"Package check incomplete: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
