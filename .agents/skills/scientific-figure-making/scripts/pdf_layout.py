"""Locate likely clipping and collisions in visible PDF text and straight strokes."""

from collections import Counter
from itertools import combinations


def _interior(rect):
    inset = min(0.8, rect.width / 5, rect.height / 5)
    return type(rect)(rect.x0 + inset, rect.y0 + inset, rect.x1 - inset, rect.y1 - inset)


def _line_enters_box(start, end, box):
    """Intersect an actual line segment with the interior of a rectangle."""
    first, last = 0.0, 1.0
    for a, b, low, high in (
        (start.x, end.x, box.x0, box.x1),
        (start.y, end.y, box.y0, box.y1),
    ):
        if a == b:
            if not low < a < high:
                return False
            continue
        left, right = sorted(((low - a) / (b - a), (high - a) / (b - a)))
        first, last = max(first, left), min(last, right)
        if first >= last:
            return False
    return True


def _text_boxes(page, pdf):
    seen = set()
    for trace in page.get_texttrace():
        if trace["type"] == 3 or trace.get("opacity", 1) <= 0:
            continue
        text = "".join(chr(char[0]) for char in trace["chars"]).strip()
        box = pdf.Rect(trace["bbox"])
        if not text or not box.is_valid or box.is_empty or box.is_infinite:
            continue
        key = (text, tuple(box))
        if key not in seen:
            seen.add(key)
            yield text, box, trace["size"]


def _straight_strokes(paths, pdf):
    for path in paths:
        if path["type"] not in {"s", "fs"} or path.get("stroke_opacity", 1) == 0:
            continue
        segments = []
        for item in path["items"]:
            if item[0] == "l":
                segments.append((item[1], item[2]))
            elif item[0] == "re":
                rect = item[1]
                edges = (rect.tl, rect.tr, rect.br, rect.bl, rect.tl)
                segments.extend(zip(edges, edges[1:]))
        if segments:
            bounds = pdf.Rect(path["rect"])
            # Horizontal and vertical rules can have a zero-height or zero-width bbox.
            bounds = pdf.Rect(bounds.x0 - 0.05, bounds.y0 - 0.05, bounds.x1 + 0.05, bounds.y1 + 0.05)
            yield bounds, segments


def _print_metrics(page, boxes, paths, scale, font_floor, stroke_floor, issues, hard):
    """Measure in PDF points after uniform placement at the requested width."""
    sizes = Counter(round(size * scale, 2) for _, _, size in boxes)
    widths = [p["width"] * scale for p in paths if p["type"] in {"s", "fs"}
              and p.get("stroke_opacity", 1) > 0 and p.get("width") is not None]
    number = page.number + 1
    small = [(label, size * scale) for label, _, size in boxes if size * scale < font_floor - 1e-4]
    if small:
        label, size = min(small, key=lambda item: item[1])
        issues.append(("FAIL" if "min_font_pt" in hard else "WARN", f"Page {number}: {len(small)} text runs below {font_floor:g} pt; "
                               f"smallest {size:.2f} pt ({label[:45]!r})."))
    thin = sum(width < stroke_floor - 1e-4 for width in widths)
    if not widths and "min_stroke_pt" in hard:
        issues.append(("UNKNOWN", f"Page {number}: no measurable strokes"))
    if thin:
        issues.append(("FAIL" if "min_stroke_pt" in hard else "WARN", f"Page {number}: {thin} thin strokes below {stroke_floor:g} pt; "
                               f"minimum {min(widths):.3f} pt (zero denotes a device hairline)."))
    return {"page": number, "display_width_in": round(page.rect.width * scale / 72, 4),
            "scale": round(scale, 5), "font_pt_counts": dict(sorted(sizes.items())),
            "min_stroke_pt": round(min(widths), 4) if widths else None}


def _page_findings(page, boxes, paths, pdf, scale):
    visible = page.rect * page.derotation_matrix
    targets = [(label, box, _interior(box)) for label, box, _ in boxes]
    strokes = list(_straight_strokes(paths, pdf))
    marks = [(p["rect"].tl + p["rect"].br) * 0.5 for p in paths
             if p.get("fill") is not None and p.get("fill_opacity", 1) > 0
             and 1 <= p["rect"].width * scale <= 12 and 1 <= p["rect"].height * scale <= 12]
    for label, box, interior in targets:
        coords = ", ".join(f"{value:.1f}" for value in box)
        at = f"page {page.number + 1}, text at ({coords}) pt"
        if any(interior.contains(center) for center in marks):
            yield ("WARN", f"Possible data marker under label {label[:60]!r} on {at}.")
        if not visible.contains(interior):
            yield ("WARN", f"Possible clipped label {label[:60]!r} on {at}.")
        if any(
            bounds.intersects(interior)
            and any(_line_enters_box(start, end, interior) for start, end in segments)
            for bounds, segments in strokes
        ):
            yield ("WARN", f"Possible stroke through label {label[:60]!r} on {at}.")
    for (a, first, a_inner), (b, _, b_inner) in combinations(targets, 2):
        if a_inner.intersects(b_inner):
            coords = ", ".join(f"{value:.1f}" for value in first)
            yield ("WARN", f"Possible text overlap {a[:60]!r} / {b[:60]!r} on page {page.number + 1} at ({coords}) pt.")


def inspect_pdf_layout(path, display_width_in=None, min_font_pt=7.0, min_stroke_pt=0.4, hard=()):
    """Return localized candidates and coverage metadata for a final PDF file."""
    try:
        import fitz as pdf  # PyMuPDF is also used by the optional preview renderer.
    except ImportError:
        return [("UNKNOWN", "Rendered geometry not checked: PyMuPDF is unavailable.")], {}

    issues = []
    metrics = []
    checked = []
    no_text = []
    try:
        with pdf.open(path) as document:
            for page in document:
                boxes = list(_text_boxes(page, pdf))
                paths = page.get_drawings()
                scale = display_width_in * 72 / page.rect.width if display_width_in else 1.0
                metrics.append(_print_metrics(page, boxes, paths, scale, min_font_pt, min_stroke_pt, issues, hard))
                if boxes:
                    issues.extend(_page_findings(page, boxes, paths, pdf, scale))
                    checked.append(page.number + 1)
                else:
                    no_text.append(page.number + 1)
    except (RuntimeError, ValueError, AttributeError) as error:
        issues.append(("UNKNOWN", f"Rendered geometry inspection incomplete: {error}"))
    if no_text:
        issues.append(("UNKNOWN", f"No inspectable visible text on pages {no_text}; check the render visually."))
    if not checked and not no_text and not issues:
        issues.append(("UNKNOWN", "Rendered geometry not checked: PDF contains no pages."))
    info = {"pdf_layout_pages_checked": checked, "pdf_print_metrics": metrics}
    return issues, info
