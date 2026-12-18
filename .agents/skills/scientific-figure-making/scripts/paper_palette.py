"""Choose a categorical palette once and reuse named styles across manuscript figures."""
import argparse
import json
import os
from pathlib import Path
import re
import tempfile

# Order high-contrast pairs first. Hex values live only in the project style profile.
ORDER = {
    "Xiaomi": ("orange", "blue", "teal", "dark_red", "brown_gray", "coral"),
    "Google": ("blue", "red", "green", "yellow", "dark_gray", "light_gray"),
    "Microsoft": ("blue", "red", "green", "gray", "yellow", "olive"),
}
KINDS = ("line", "scatter", "bar", "box", "diagram")
MARKERS = ("o", "s", "^", "D", "v", "P", "X", "<", ">", "h", "*", "p")
LINES = ("-", "--", "-.", ":", "--", "-.")
HATCHES = ("", "//", "..", "\\\\", "xx", "++", "oo", "**", "--", "||", "OO", "///")


def select_palette(kind, count):
    if kind not in KINDS or type(count) is not int or count < 1:
        raise ValueError("Use a categorical figure kind and a positive integer series count")
    if kind in {"line", "scatter"}:
        if count <= 2:
            return "Xiaomi"
        return "Google" if count <= 4 else "Microsoft"
    return "Google" if count <= 3 else "Microsoft"


def _style(kind, slot, color):
    style = {"color": color}
    if kind in {"line", "scatter"}:
        style["marker"] = MARKERS[slot % len(MARKERS)]
        if kind == "line":
            style["linestyle"] = LINES[(slot + slot // 6) % len(LINES)]
            style["markeredgecolor"] = "#374151"
            style["markeredgewidth"] = 0.55
        else:
            style["edgecolors"] = "#374151"
            style["linewidths"] = 0.55
    elif kind in {"bar", "box"}:
        style = {"facecolor": color, "edgecolor": "#374151", "hatch": HATCHES[slot % len(HATCHES)]}
    return style


def paper_palette(series, *, kind="line", paper="main", max_series=None, preset=None,
                  approved=None, root=".", preview=False):
    """Return preset, colors and plotting kwargs. Register stable IDs in planned order."""
    if not re.fullmatch(r"[\w-]{1,96}", paper):
        raise ValueError("Use a short manuscript ID with letters, digits, underscores or hyphens")
    if isinstance(series, str):
        raise ValueError("Supply a sequence of series IDs")
    names = list(series)
    if not names or any(not isinstance(k, str) or not k.strip() or k.strip() != k for k in names):
        raise ValueError("Use nonempty series IDs without surrounding whitespace")
    if len(set(names)) != len(names):
        raise ValueError("Use a unique ID for each series")
    selected = select_palette(kind, len(names) if max_series is None else max_series)
    base = Path(root).resolve()
    resources = base / "resources"
    profile = resources / "author-figure-style.json"
    path = resources / f"palette-{paper}.json"
    if any(p.resolve() != p or p.is_symlink() for p in (resources, profile, path)):
        raise ValueError("Keep palette files inside the project")
    presets = json.loads(profile.read_text(encoding="utf-8-sig"))["palette_presets"]
    previous = json.loads(path.read_text(encoding="utf-8-sig")) if path.exists() else None
    if previous is not None:
        if previous["paper"] != paper or previous["version"] != 1:
            raise ValueError("Manuscript or palette format mismatch")
        if preset and preset != previous["preset"]:
            raise ValueError("The manuscript already uses a different palette")
        preset = previous["preset"]
    preset = preset or selected
    if preset not in ORDER:
        raise ValueError("Unsupported palette")
    colors = [presets[preset][k] for k in ORDER[preset]]
    assigned = dict(previous["colors"]) if previous is not None else {}
    for name, value in (approved or {}).items():
        if name not in names or (name in assigned and assigned[name].lower() != value.lower()):
            raise ValueError(f"Conflicting or unknown approved series: {name}")
        assigned.setdefault(name, value)
    if not all(isinstance(c, str) and re.fullmatch("#[0-9a-fA-F]{6}", c)
               for c in [*colors, *assigned.values()]):
        raise ValueError("Expected six-digit hex colors")
    used = {c.lower() for c in assigned.values()}
    for name in names:
        if name not in assigned:
            assigned[name] = next((c for c in colors if c.lower() not in used), colors[len(assigned) % len(colors)])
            used.add(assigned[name].lower())
    record = {"version": 1, "paper": paper, "preset": preset, "colors": assigned}
    if not preview and previous != record:
        # Compare under an exclusive lock so concurrent plotting jobs cannot drop a mapping.
        lock = path.with_suffix(".lock")
        with lock.open("x") as handle:
            handle.write(str(os.getpid()))
        try:
            latest = json.loads(path.read_text(encoding="utf-8-sig")) if path.exists() else None
            if latest != previous:
                raise ValueError("Palette changed during planning; retry with the current mapping")
            with tempfile.NamedTemporaryFile("w", dir=resources, delete=False, encoding="utf-8") as tmp:
                json.dump(record, tmp, ensure_ascii=False, indent=2)
            os.replace(tmp.name, path)
        finally:
            lock.unlink()
    slots = {key: i for i, key in enumerate(assigned)}
    return {"preset": preset, "styles": {n: _style(kind, slots[n], assigned[n]) for n in names},
            "faceting_recommended": len(names) > 6 or len(set(assigned[n].lower() for n in names)) < len(names)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("series", nargs="+")
    parser.add_argument("--paper", default="main")
    parser.add_argument("--kind", choices=KINDS, default="line")
    parser.add_argument("--max-series", type=int)
    parser.add_argument("--preset", choices=ORDER)
    parser.add_argument("--preview", action="store_true")
    try:
        print(json.dumps(paper_palette(**vars(parser.parse_args())), ensure_ascii=False, indent=2))
    except (KeyError, ValueError, OSError, TypeError) as exc:
        parser.error(str(exc))
