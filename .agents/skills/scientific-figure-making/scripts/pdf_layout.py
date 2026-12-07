"""Locate likely clipping and collisions in visible PDF text and straight strokes."""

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
            yield text, box


def _straight_strokes(page, pdf):
    for path in page.get_drawings():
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


def _page_findings(page, boxes, pdf):
    visible = page.rect * page.derotation_matrix
    targets = [(label, box, _interior(box)) for label, box in boxes]
    strokes = list(_straight_strokes(page, pdf))
    for label, box, interior in targets:
        coords = ", ".join(f"{value:.1f}" for value in box)
        at = f"page {page.number + 1}, text at ({coords}) pt"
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


def inspect_pdf_layout(path):
    """Return localized candidates and coverage metadata for a final PDF file."""
    try:
        import fitz as pdf  # PyMuPDF is also used by the optional preview renderer.
    except ImportError:
        return [("UNKNOWN", "Rendered geometry not checked: PyMuPDF is unavailable.")], {}

    issues = []
    checked = []
    no_text = []
    try:
        with pdf.open(path) as document:
            for page in document:
                boxes = list(_text_boxes(page, pdf))
                if boxes:
                    issues.extend(_page_findings(page, boxes, pdf))
                    checked.append(page.number + 1)
                else:
                    no_text.append(page.number + 1)
    except (RuntimeError, ValueError, AttributeError) as error:
        issues.append(("UNKNOWN", f"Rendered geometry inspection incomplete: {error}"))
    if no_text:
        issues.append(("UNKNOWN", f"No inspectable visible text on pages {no_text}; check the render visually."))
    if not checked and not no_text and not issues:
        issues.append(("UNKNOWN", "Rendered geometry not checked: PDF contains no pages."))
    info = {"pdf_layout_pages_checked": checked}
    return issues, info
