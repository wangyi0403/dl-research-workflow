"""Read explicit local TeX inputs in document order and keep source locations."""
from __future__ import annotations

import re
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

# Mask examples and comments without shifting offsets used to recover original lines.
IGNORED = re.compile(
    r"\\begin\{(?P<env>verbatim\*?|Verbatim|lstlisting|minted|comment)\}.*?\\end\{(?P=env)\}"
    r"|\\verb\*?(?P<delimiter>[^\s\w])[^\n]*?(?P=delimiter)"
    r"|\\[%\\]|%[^\n]*", re.DOTALL
)
COMMAND = re.compile(
    r"\\(?P<kind>input|includeonly|include)(?![A-Za-z@])\s*"
    r"(?:\{(?P<braced>[^{}]*)\}|(?P<bare>[^\s{}%\\]+))?"
)


def mask_example_or_comment(match):
    return "".join("\n" if c == "\n" else " " for c in match[0])


class TexSources:
    def __init__(self, source: Path):
        self.root = source.resolve()
        self.documents: dict[Path, str] = {}
        self.lines: list[str] = []
        self.locations: list[tuple[Path, int]] = []
        self.errors: list[str] = []
        self.include_only: set[str] | None = None
        self._visit(self.root, ())
        self.bound_uses: set[str] = set()
        self._expand_bound_values()

    def _expand_bound_values(self):
        from bind_result_values import DEFINITION, MARKER, USE
        values = {}
        generated = set()
        for path, text in self.documents.items():
            if text.splitlines()[:1] != [MARKER]:
                continue
            generated.add(path)
            for line in text.splitlines()[1:]:
                if not line.strip() or line.startswith("%"):
                    continue
                match = DEFINITION.fullmatch(line)
                if not match or match[1] in values:
                    self.errors.append(f"Invalid or duplicate generated value in {path}")
                    continue
                values[match[1]] = match[2]
        if not generated:
            return
        for i, (origin, _) in enumerate(self.locations):
            if origin in generated:
                self.lines[i] = ""
        masked = IGNORED.sub(mask_example_or_comment, self.text).split("\n")
        for i, line in enumerate(masked):
            for match in reversed(list(USE.finditer(line))):
                key = match[1]
                if key not in values:
                    path, number = self.locations[i]
                    self.errors.append(f"Undefined manuscript value {key} at {path}:{number}")
                    continue
                self.bound_uses.add(key)
                self.lines[i] = self.lines[i][:match.start()] + values[key] + self.lines[i][match.end():]

    @property
    def text(self):
        return "\n".join(self.lines)

    def _emit(self, text: str, path: Path, number: int):
        self.lines.append(text)
        self.locations.append((path, number))

    def _visit(self, path: Path, parents: tuple[Path, ...]):
        if path in parents:
            self.errors.append(f"Circular TeX input: {path}")
            return
        if not path.is_file():
            self.errors.append(f"Included TeX file not found: {path}")
            return
        if path not in self.documents:
            self.documents[path] = path.read_text(encoding="utf-8-sig")
        text = self.documents[path]
        masked = IGNORED.sub(mask_example_or_comment, text)
        cursor, first_line = 0, 1
        for match in COMMAND.finditer(masked):
            kind = match["kind"]
            arg = match["braced"] if match["braced"] is not None else match["bare"]
            if kind == "includeonly":
                if arg is not None:
                    self.include_only = {v.strip().removesuffix(".tex") for v in arg.split(",")}
                continue
            prefix = text[cursor:match.start()]
            self._emit_chunk(prefix, path, first_line, before_include=True)
            number = first_line + prefix.count("\n")
            cursor = match.end()
            first_line = number + match[0].count("\n")
            target = (arg or "").strip()
            if not target or any(c in target for c in "\\#{}"):
                self.errors.append(f"Unresolved TeX input at {path}:{number}")
                continue
            if kind == "include" and self.include_only is not None and target.removesuffix(".tex") not in self.include_only:
                continue
            child = Path(target)
            if not child.suffix:
                child = child.with_suffix(".tex")
            base = self.root.parent / child
            if not base.is_file() and (path.parent / child).is_file():
                base = path.parent / child
            self._visit(base.resolve(), (*parents, path))
        self._emit_chunk(text[cursor:], path, first_line)

    def _emit_chunk(self, chunk: str, path: Path, first_line: int, before_include=False):
        for offset, line in enumerate(chunk.splitlines(keepends=True)):
            if before_include and not line.endswith("\n") and not line.strip():
                continue
            self._emit(line.rstrip("\n"), path, first_line + offset)

    def require_complete(self):
        if self.errors:
            raise ValueError("\n".join(dict.fromkeys(self.errors)))

    @contextmanager
    def checker_path(self):
        """Supply a full text input for checkers that accept only a file path."""
        if len(self.documents) == 1 and self.include_only is None:
            yield self.root
            return
        with TemporaryDirectory(prefix="paper-audit-tex-") as directory:
            path = Path(directory) / self.root.name
            path.write_text(self.text, encoding="utf-8")
            yield path
