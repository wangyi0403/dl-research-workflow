"""Record verified build inputs and trace changed files through the figure chain."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile

INDEX = Path("results/figures/figure-links.json")


def local(name):
    root = Path.cwd().resolve()
    path = (root / name).resolve()
    return path.relative_to(root).as_posix()


def fingerprint(name):
    h = hashlib.sha256()
    with Path(name).open("rb") as file:
        for chunk in iter(lambda: file.read(1048576), b""):
            h.update(chunk)
    return h.hexdigest()


def load():
    if not INDEX.exists():
        return {}
    book = json.loads(INDEX.read_text(encoding="utf-8"))
    if not isinstance(book, dict) or not book:
        raise ValueError("Empty or invalid figure bindings")
    for name, entry in book.items():
        if not entry["inputs"] or any(local(p) != p for p in [name, *entry["inputs"]]):
            raise ValueError(f"Invalid binding for {name}")
    return book


def check(book, targets=None, *, hashes=None):
    hashes = {} if hashes is None else hashes
    result, active = {}, set()

    def changed(name, previous):
        if name not in hashes:
            hashes[name] = fingerprint(name) if Path(name).is_file() else None
        return hashes[name] != previous

    def visit(name):
        if name in active:
            raise ValueError(f"Dependency cycle at {name}")
        if name not in result:
            active.add(name)
            entry = book[name]
            reasons = [name] if changed(name, entry["sha256"]) else []
            for p, expected in entry["inputs"].items():
                upstream = p in book and visit(p)
                if upstream or changed(p, expected):
                    reasons.append(p)
            active.remove(name)
            result[name] = reasons
        return result[name]

    for name in book if targets is None else targets:
        visit(name)
    return {name: reasons for name, reasons in result.items() if reasons}


def record(output, inputs, fls=None):
    name = local(output)
    if not INDEX.resolve().is_relative_to(Path.cwd().resolve()) or INDEX.is_symlink():
        raise ValueError("Index must stay in the project")
    book = load()
    inputs = list(dict.fromkeys(map(local, inputs)))
    if not inputs or INDEX.as_posix() in [name, *inputs]:
        raise ValueError("Provide real build inputs")
    if fls:
        # Check declared image paths against the actual recorder output of this build.
        lines = Path(local(fls)).read_text(encoding="utf-8", errors="replace").splitlines()
        pwd = next((Path(line[4:]) for line in lines if line.startswith("PWD ")), None)
        if not pwd or not pwd.is_absolute():
            raise ValueError("Missing recorder working directory")
        seen = {(pwd / line[6:]).resolve() for line in lines if line.startswith("INPUT ")}
        exports = {(pwd / line[7:]).resolve() for line in lines if line.startswith("OUTPUT ")}
        graphics = [p for p in inputs if Path(p).suffix.lower() in {".pdf", ".png", ".jpg", ".jpeg", ".eps"}]
        if not graphics or Path(name).resolve() not in exports or any(Path(p).resolve() not in seen for p in graphics):
            raise ValueError("Recorder does not confirm these figures and output")
    hashes = {p: fingerprint(p) for p in [name, *inputs]}
    book[name] = {"sha256": hashes[name], "inputs": {p: hashes[p] for p in inputs}}
    pending = check(book, [name], hashes=hashes)
    if name in pending:
        raise ValueError(f"Rebuild affected inputs first: {pending[name]}")
    INDEX.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", dir=INDEX.parent, delete=False, encoding="utf-8") as f:
        json.dump(book, f, ensure_ascii=False, sort_keys=True, indent=2)
    os.replace(f.name, INDEX)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    add = sub.add_parser("record", help="After verifying a build, replace the named output's input set")
    add.add_argument("output")
    add.add_argument("inputs", nargs="+")
    add.add_argument("--fls", help="Also confirm image usage in this TeX recorder log")
    sub.add_parser("check").add_argument("--output", action="append", help="Output and its ancestors; repeat for a batch")
    args = parser.parse_args()
    if args.action == "record":
        record(args.output, args.inputs, args.fls)
        print(f"Recorded {args.output}")
        return 0
    book = load()
    if not book:
        print("UNKNOWN: no recorded figure builds")
        return 3
    targets = list(dict.fromkeys(map(local, args.output))) if args.output else None
    if targets and any(t not in book for t in targets):
        raise ValueError("Output has no recorded build")
    pending = check(book, targets)
    for name, inputs in pending.items():
        print(f"REVIEW {name} <- {', '.join(inputs)}")
    print(f"{len(targets or book)} target(s), {len(pending)} affected including dependencies")
    return 2 if pending else 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, TypeError, KeyError, RecursionError) as exc:
        print(f"UNKNOWN: {exc}")
        raise SystemExit(3)
