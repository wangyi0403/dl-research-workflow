"""Render alternative graphics in an isolated copy of a trusted LaTeX paper."""

import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

import fitz
from PIL import Image, ImageDraw


FLOAT = re.compile(r"\\begin\s*\{(figure\*?)\}(.*?)\\end\s*\{\1\}", re.S)
GRAPHIC = re.compile(r"\\includegraphics\s*(\[[^\]]*\])?\s*\{[^{}]+\}")


def substitute(source, label, candidate, span):
    # Keep offsets intact while excluding comments from the match.
    code = re.sub(r"(?<!\\)%[^\n]*", lambda m: " " * len(m[0]), source)
    key = re.compile(r"\\label\s*\{\s*" + re.escape(label) + r"\s*\}")
    floats = [f for f in FLOAT.finditer(code) if key.search(f[2])]
    if len(floats) != 1 or len(key.findall(code)) != 1:
        raise ValueError("Expected one figure or figure* with this label in the selected source")
    block = floats[0]
    graphics = list(GRAPHIC.finditer(block[2]))
    if len(graphics) != 1 or block[2].count(r"\includegraphics") != 1:
        raise ValueError("Preview needs a single direct includegraphics in the labeled float")
    graphic = graphics[0]
    options = graphic[1] or ""
    if span != "keep":
        if options and not re.fullmatch(r"\[\s*width\s*=\s*[^,]+\]", options):
            raise ValueError("Span comparison requires simple width options; use keep for custom crops")
        options = r"[width=\linewidth]"
    env = {"keep": block[1], "single": "figure", "double": "figure*"}[span]
    body = source[block.start(2):block.end(2)]
    # A deferred write follows the float onto its physical page, even with Roman front matter.
    replacement = (r"\begingroup\sbox0{\includegraphics" + options + "{" + candidate + "}}"
                   r"\typeout{AH-WIDTH=\the\wd0}\usebox0"
                   r"\write16{AH-PAGE=\the\ReadonlyShipoutCounter}\endgroup")
    body = body[:graphic.start()] + replacement + body[graphic.end():]
    return source[:block.start()] + r"\begin{" + env + "}" + body + r"\end{" + env + "}" + source[block.end():]


def copy_inputs(folder, names):
    skip = shutil.ignore_patterns(".git", ".env*", "*.key", "*.pem", "build", "__pycache__", "*.aux", "*.log", "*.fls",
                                  "*.fdb_latexmk", "*.synctex.gz")
    return set(skip(folder, names)) | {n for n in names if (Path(folder) / n).is_symlink()
                                       or getattr(os.path, "isjunction", lambda _: False)(Path(folder) / n)}


def render(paper, original, main, source, label, candidate, span, engine, output):
    temp = str(paper.parent)
    image = "ah-preview-" + output.stem + candidate.suffix.lower()
    if (paper / image).exists():
        raise ValueError(f"Reserved preview filename already used: {image}")
    shutil.copyfile(candidate, paper / image)
    tex = paper / source
    tex.write_text(substitute(original, label, image, span), encoding="utf-8")
    build = paper / ("build-" + output.stem)
    build.mkdir()
    cmd = ["latexmk", "-norc", "-" + engine, "-no-shell-escape", "-halt-on-error",
           "-interaction=nonstopmode", f"-outdir={build.name}", "./" + main.name]
    env = dict(os.environ, TMP=temp, TEMP=temp, TMPDIR=temp, openout_any="p")
    run = subprocess.run(cmd, cwd=paper, env=env, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, timeout=180)
    if run.returncode:
        raise ValueError("LaTeX compilation failed:\n" + run.stdout.decode(errors="replace")[-1800:])
    log = (build / main.with_suffix(".log")).read_text(encoding="utf-8", errors="replace")
    pages = re.findall(r"^AH-PAGE=(\d+)", log, re.M)
    widths = re.findall(r"^AH-WIDTH=([\d.]+)pt", log, re.M)
    if len(pages) != 1 or len(widths) != 1:
        raise ValueError("Cannot verify unique rendered page and width; inspect the float manually")
    page = int(pages[0])
    width = float(widths[0]) / 72.27
    with fitz.open(build / main.with_suffix(".pdf")) as doc:
        if not 1 <= page <= len(doc):
            raise ValueError("Invalid physical page reported by LaTeX")
        doc[page - 1].get_pixmap(dpi=144).save(output)
        summary = f"{span} | page {page}/{len(doc)} | width {width:.4f} in"
    warnings = [line for line in log.splitlines() if "undefined" in line.lower() or "Overfull" in line]
    print(f"{candidate.name} | {summary} | {output}", *warnings[:6], sep="\n")
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidates", nargs="+", type=Path)
    parser.add_argument("--main", type=Path, default=Path("main.tex"), help="Filename in paper/")
    parser.add_argument("--source", type=Path, help="File containing the float relative to paper/")
    parser.add_argument("--label", required=True)
    parser.add_argument("--span", choices=["keep", "single", "double", "both"], default="keep")
    parser.add_argument("--engine", choices=["pdf", "xelatex", "lualatex"], default="pdf")
    args = parser.parse_args()
    root = Path.cwd().resolve()
    source = args.source or args.main
    if not re.fullmatch(r"[\w. -]+\.tex", str(args.main)) or args.main.name != str(args.main):
        parser.error("--main must be a .tex filename in paper/")
    if source.anchor or ".." in source.parts or source.suffix != ".tex":
        parser.error("--source must be a relative .tex path in paper/")
    if any(not (root / "paper" / f).is_file() for f in (source, args.main)):
        parser.error("Run from the project root and check the main and source paths")
    if any(not f.is_file() or f.suffix.lower() not in (".pdf", ".png", ".jpg", ".jpeg") for f in args.candidates):
        parser.error("Expected PDF, PNG or JPEG candidate files")
    tmp = root / "tmp"
    if any(p.resolve() != p for p in (tmp, root / "paper", root / "results/figures")):
        parser.error("Expected project-local paper, figures and temporary directories")
    tmp.mkdir(exist_ok=True)
    out = Path(tempfile.mkdtemp(prefix="figure-preview-", dir=tmp))
    spans = ["single", "double"] if args.span == "both" else [args.span]
    tiles = []
    # Keep one source snapshot per comparison and a clean build directory per variant.
    with tempfile.TemporaryDirectory(dir=out, prefix="work-") as temp:
        work = Path(temp)
        paper = work / "paper"
        shutil.copytree(root / "paper", paper, ignore=copy_inputs)
        figures = root / "results/figures"
        if figures.is_dir():
            shutil.copytree(figures, work / "results/figures", ignore=copy_inputs)
        original = (paper / source).read_text(encoding="utf-8")
        for i, candidate in enumerate(args.candidates, 1):
            for span in spans:
                path = out / f"{i}-{span}.png"
                summary = render(paper, original, args.main, source, args.label, candidate, span, args.engine, path)
                with Image.open(path) as page:
                    page.thumbnail((620, 880))
                    tile = Image.new("RGB", (640, 920), "#e4e8ee")
                    ImageDraw.Draw(tile).text((12, 8), f"{i} | {summary}", fill="#17304c")
                    tile.paste(page, ((640 - page.width) // 2, 30))
                    tiles.append(tile)
    if len(tiles) > 1:
        sheet = Image.new("RGB", (1280, 920 * ((len(tiles) + 1) // 2)), "#e4e8ee")
        for j, tile in enumerate(tiles):
            sheet.paste(tile, (640 * (j % 2), 920 * (j // 2)))
        sheet.save(out / "comparison.png")
        print(out / "comparison.png")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        raise SystemExit(str(error)) from error
