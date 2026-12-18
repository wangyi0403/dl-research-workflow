"""Inspect live Matplotlib objects. No script loading, file writes or data repair."""
import hashlib

import numpy as np
from matplotlib import colors
from matplotlib.collections import PathCollection, QuadMesh
from matplotlib.container import BarContainer, ErrorbarContainer


def digest(*arrays):
    h = hashlib.sha256()
    for value in arrays:
        a = np.ma.asarray(value)
        if a.dtype.hasobject:
            raise ValueError("Need numeric rendered coordinates")
        h.update(str((a.shape, a.dtype.str)).encode())
        h.update(np.ma.getmaskarray(a).tobytes())
        h.update(np.ma.filled(a, 0).tobytes())
    return h.hexdigest()


def _color(obj):
    if hasattr(obj, "get_color"):
        c = obj.get_color()
    elif hasattr(obj, "get_facecolor"):
        c = obj.get_facecolor()
    else:
        return None
    rgba = colors.to_rgba_array(c)
    return colors.to_hex(rgba[0]) if len(rgba) and np.allclose(rgba, rgba[0]) else None


def _series(ax):
    owned = set()
    for obj in ax.containers:
        if isinstance(obj, ErrorbarContainer):
            line, caps, bars = obj.lines
            owned.update([line, *caps, *bars])
            yield obj, "error", line, [s for b in bars for s in b.get_segments()]
        elif isinstance(obj, BarContainer):
            owned.update(obj.patches)
            yield obj, "bar", None, list(obj.patches)
    for obj in [*ax.lines, *ax.collections, *ax.images, *ax.patches]:
        if obj in owned:
            continue
        if obj in ax.lines:
            yield obj, "line", obj, []
        elif isinstance(obj, PathCollection):
            yield obj, "scatter", None, []
        elif isinstance(obj, QuadMesh) or obj in ax.images:
            yield obj, "grid", None, []
        else:
            yield obj, "unsupported", None, []


def style_series(fig, styles):
    """Apply only cosmetic properties to explicitly named lines or scatter groups."""
    allowed = {"color", "linestyle", "marker", "linewidth", "markersize"}
    changes = []
    used = set()
    for ax in fig.axes:
        seen = set()
        for obj, kind, line, _ in _series(ax):
            name = obj.get_label()
            if name not in styles:
                continue
            if not name or name.startswith("_") or name in seen:
                raise ValueError(f"Ambiguous series: {name}")
            props = styles[name]
            if any(k not in (allowed if line is not None else {"color"}) for k in props):
                raise ValueError(f"Unsupported style for {name}")
            if kind == "scatter" and obj.get_array() is None and _color(obj):
                changes.append((obj, props))
            elif line is not None:
                changes.append((line, props))
            else:
                raise ValueError(f"Cannot safely style {name}")
            seen.add(name)
            used.add(name)
    for artist, props in changes:
        artist.set(**props)
    return sorted(styles.keys() - used)


def panel_mm(fig, width_mm, *, rows=(), columns=(), gap_mm=0, tolerance_mm=0.5, labels=()):
    """Compare final axes edges, gutters and panel tags for a declared regular layout."""
    if not np.isfinite([width_mm, gap_mm, tolerance_mm]).all() or width_mm <= 0 or min(gap_mm, tolerance_mm) < 0:
        raise ValueError("Invalid dimensions")
    fig.canvas.draw()
    scale = width_mm / fig.bbox.width
    axes = [a for a in fig.axes if a.get_visible() and getattr(a, "_colorbar", None) is None]
    boxes = np.array([a.bbox.extents for a in axes]) * scale
    issues = []
    for groups, edges, axis in ((rows, [1, 3], 0), (columns, [0, 2], 1)):
        for group in groups:
            if not group or min(group) < 0 or max(group) >= len(boxes):
                raise ValueError("Invalid panel index")
            parts = boxes[list(group)]
            if np.ptp(parts[:, edges], axis=0).max() > tolerance_mm:
                issues.append(("WARN", f"Check alignment of panels {group}"))
            parts = parts[parts[:, axis].argsort()]
            if np.any(parts[1:, axis] - parts[:-1, axis+2] < gap_mm - tolerance_mm):
                issues.append(("WARN", f"Check gap or overlap of panels {group}"))
    if labels and (len(labels) != len(axes) or len(set(labels)) != len(labels)):
        issues.append(("WARN", "Check panel count or repeated labels"))
    for ax, label in zip(axes, labels):
        texts = [t.get_text().strip() for t in ax.texts if t.get_visible()]
        if texts.count(label) != 1:
            issues.append(("WARN", f"Check panel label {label}"))
    return boxes.tolist(), issues


def inspect_plot(fig, before=None):
    """Return a portable snapshot and (severity, reason) findings for a style edit."""
    fig.canvas.draw()
    state, issues, palette = {}, [], {}
    for i, ax in enumerate(fig.axes):
        if getattr(ax, "_colorbar", None) is not None:
            continue
        panel = f"panel {i+1}"
        state[panel] = [ax.get_xscale(), ax.get_yscale(), *map(float, ax.get_xlim()),
                        *map(float, ax.get_ylim()), ax.get_visible()]
        labels = {}
        for j, (obj, kind, line, extra) in enumerate(_series(ax)):
            label = obj.get_label()
            named = isinstance(label, str) and label and not label.startswith("_")
            name = label if named else f"#{j}"
            key = f"{panel}/{kind}/{name}"
            if key in state:
                issues.append(("UNKNOWN", f"{key}: duplicate series name"))
                key += f"#{j}"
            if kind == "unsupported":
                issues.append(("UNKNOWN", f"{key}: {type(obj).__name__} needs manual review"))
                continue
            values, meta = [], []
            if line is not None:
                values.append(line.get_xydata())
                meta.append(line.get_visible())
            if kind == "error":
                values.extend(extra)
                if line is not None:
                    points = line.get_xydata()
                    for bar in obj.lines[2]:
                        segments = bar.get_segments()
                        if len(segments) != len(points):
                            issues.append(("UNKNOWN", f"{key}: check sparse error bars"))
                        elif any(s.shape == (2, 2) and np.isfinite(p).all()
                                 and not np.all((s.min(axis=0) <= p) & (p <= s.max(axis=0)))
                                 for p, s in zip(points, segments)):
                            issues.append(("WARN", f"{key}: error bar misses data point"))
                meta.extend(b.get_visible() for b in obj.lines[2])
                if line is not None and any(_color(b) not in (None, _color(line)) for b in obj.lines[2]):
                    issues.append(("WARN", f"{key}: confirm error bar color"))
            elif kind == "bar":
                values.append([p.get_bbox().extents for p in extra])
                meta.extend(p.get_visible() for p in extra)
                axis = ax.get_yaxis() if obj.orientation == "vertical" else ax.get_xaxis()
                lo, hi = sorted(axis.get_view_interval())
                if axis.get_scale() == "linear" and not lo <= 0 <= hi:
                    issues.append(("WARN", f"{key}: bar axis excludes zero"))
            elif kind in ("scatter", "grid"):
                if kind == "scatter":
                    values.extend([obj.get_offsets(), obj.get_sizes()])
                elif isinstance(obj, QuadMesh):
                    values.append(obj.get_coordinates())
                else:
                    values.append(obj.get_extent())
                    meta.append(obj.origin)
                meta.append(obj.get_visible())
                if obj.get_array() is not None:
                    a = np.ma.asarray(obj.get_array())
                    values.append(a)
                    if a.ndim < 3:
                        lo, hi = obj.get_clim()
                        meta.extend([type(obj.norm).__name__, float(lo), float(hi)])
                        if np.ma.any((a < lo) | (a > hi)):
                            issues.append(("WARN", f"{key}: color range clips values"))
            if kind in ("line", "scatter", "error") and values:
                for d, scale in enumerate((ax.get_xscale(), ax.get_yscale())):
                    if scale == "log" and values[0].ndim == 2 and np.ma.any(values[0][:, d] <= 0):
                        issues.append(("WARN", f"{key}: nonpositive data on log axis"))
            state[key] = [digest(*values), *meta]
            handle = line if line is not None else (extra[0] if kind == "bar" and extra else obj)
            if named and (color := _color(handle)):
                labels.setdefault(label, []).append(color)
                if palette.setdefault(label, color) != color:
                    issues.append(("WARN", f"{key}: inconsistent color across panels"))
        legend = ax.get_legend()
        if legend:
            handles = getattr(legend, "legend_handles", getattr(legend, "legendHandles", []))
            for handle, text in zip(handles, legend.get_texts()):
                name = text.get_text()
                if len(labels.get(name, [])) != 1 or not _color(handle):
                    issues.append(("UNKNOWN", f"{panel}: unresolved legend {name!r}"))
                elif _color(handle) != labels[name][0]:
                    issues.append(("WARN", f"{panel}: legend color mismatch for {name!r}"))
    if not any("/" in k for k in state):
        issues.append(("UNKNOWN", "No supported series"))
    if before is not None:
        for key in sorted(state.keys() | before.keys()):
            if state.get(key) != before.get(key):
                issues.append(("FAIL", f"{key}: data, identity, visibility or axes changed"))
    if fig.legends:
        issues.append(("UNKNOWN", "Shared figure legends require inspection"))
    return state, issues
