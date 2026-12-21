"""Measure filled SVG paths in 24-unit coordinates, independently of raster resolution."""

import io
import itertools
import math
import xml.etree.ElementTree as ET

import numpy as np
import pathops
import shapely
import svgelements as svg
from pathops import PathOp, PathVerb

INKSCAPE = "http://www.inkscape.org/namespaces/inkscape"
STEP = 0.002
FLATNESS = 0.00001


def point_counts(geometry):
    """Count on-curve nodes and Bézier controls, including reflected handles."""
    anchors = controls = 0
    previous = None
    for segment in geometry:
        if isinstance(segment, svg.Close):
            # A final segment may already have returned to the starting node.
            if not isinstance(previous, (svg.Move, svg.Close)) and segment.start == segment.end:
                anchors -= 1
        else:
            anchors += 1
            if isinstance(segment, svg.CubicBezier):
                controls += 2
            elif isinstance(segment, svg.QuadraticBezier):
                controls += 1
        previous = segment
    return anchors, controls


def drawing(document):
    """Resolve individual fills before union so overlapping objects cannot cancel."""
    paths = []
    anchors = controls = 0
    for shape in svg.SVG.parse(io.BytesIO(document), reify=False, on_error="raise").elements():
        if not isinstance(shape, svg.Shape) or shape.values.get("visibility") == "hidden":
            continue
        attrs = shape.values
        if any(
            float(attrs.get(key, 1)) != 1 for key in ("opacity", "fill-opacity", "stroke-opacity")
        ):
            raise ValueError("Resolve transparency before comparing filled areas")
        has_stroke = shape.stroke.value is not None and shape.stroke_width
        if shape.fill.value is None and not has_stroke:
            continue
        geometry = svg.Path(shape)
        # Arc approximation, stroke expansion and union all change the node count.
        nodes, handles = point_counts(geometry)
        anchors += nodes
        controls += handles
        geometry.approximate_arcs_with_cubics(error=1 / 24)  # at most 15 degrees per cubic
        path = pathops.Path()
        for segment in geometry:
            if isinstance(segment, svg.Close):
                path.close()
            elif isinstance(segment, svg.Move):
                path.moveTo(*segment.end)
            elif isinstance(segment, svg.Line):
                path.lineTo(*segment.end)
            elif isinstance(segment, svg.QuadraticBezier):
                path.quadTo(*segment.control, *segment.end)
            elif isinstance(segment, svg.CubicBezier):
                path.cubicTo(*segment.control1, *segment.control2, *segment.end)
            else:
                raise TypeError(f"Unsupported segment {segment}")
        m = shape.transform
        matrix = (m.a, m.b, m.c, m.d, m.e, m.f)
        if shape.fill.value is not None:
            if attrs.get("fill-rule") == "evenodd":
                path.fillType = pathops.FillType.EVEN_ODD
            paths.append(path.transform(*matrix))
        if has_stroke:
            if attrs.get("stroke-dasharray", "none") != "none":
                raise ValueError("Expand dashed strokes to paths first")
            cap = attrs.get("stroke-linecap", "butt").upper()
            join = attrs.get("stroke-linejoin", "miter").upper()
            path.stroke(
                shape.stroke_width,
                pathops.LineCap[cap + "_CAP"],
                pathops.LineJoin[join + "_JOIN"],
                float(attrs.get("stroke-miterlimit", 4)),
            )
            path.convertConicsToQuads(FLATNESS)
            paths.append(path.transform(*matrix))
    result = pathops.Path()
    for path in paths:
        result = pathops.op(result, path, PathOp.UNION)
    if not result.area:
        raise ValueError("Empty vector drawing")
    return result, {"anchors": anchors, "bezier_controls": controls}


def path_data(path):
    commands = {
        PathVerb.MOVE: "M",
        PathVerb.LINE: "L",
        PathVerb.QUAD: "Q",
        PathVerb.CUBIC: "C",
        PathVerb.CLOSE: "Z",
    }
    return "".join(
        commands[verb] + " ".join(f"{n:.9g}" for pt in pts for n in pt) for verb, pts in path
    )


def layer(root, name, **attrs):
    return ET.SubElement(
        root, "g", {f"{{{INKSCAPE}}}groupmode": "layer", f"{{{INKSCAPE}}}label": name, **attrs}
    )


def areas(a, b, output):
    common = pathops.op(a, b, PathOp.INTERSECTION)
    extra = pathops.op(a, b, PathOp.DIFFERENCE)
    missing = pathops.op(b, a, PathOp.DIFFERENCE)
    root = ET.Element(
        "svg", xmlns="http://www.w3.org/2000/svg", viewBox="0 0 24 24", width="24", height="24"
    )
    for path, name, color in [
        (common, "Overlap", "#d4d8df"),
        (extra, "Extra", "#e52b3d"),
        (missing, "Missing", "#0065dc"),
    ]:
        group = layer(root, name, fill=color)
        if path.verbs:
            ET.SubElement(group, "path", d=path_data(path))
    ET.ElementTree(root).write(output)
    total = extra.area + missing.area
    union = total + common.area
    if not union:
        raise ValueError("Empty union")
    return {
        "extra": extra.area,
        "missing": missing.area,
        "overlap": common.area,
        "total": total,
        "union": union,
        "diff_ratio": total / union,
        "iou": common.area / union,
    }


def edges(path):
    """Flatten curves with error bounded by max |B''| / (8 n²) on n intervals."""
    if max(map(abs, path.controlPointBounds)) > 10000:
        raise ValueError("Check extreme path coordinates before sampling a 24-unit icon")
    pieces = []
    for verb, pts in path:
        if verb == PathVerb.MOVE:
            first = prev = pts[0]
            continue
        if verb == PathVerb.CLOSE:
            pts = (first,)
        control = np.array([prev, *pts])
        degree = len(pts)
        if degree == 1:
            line = control
        else:
            second = (
                np.linalg.norm(np.diff(control, 2, axis=0), axis=1).max() * degree * (degree - 1)
            )
            n = max(1, math.ceil(math.sqrt(second / (8 * FLATNESS))))
            t = np.linspace(0, 1, n + 1)[:, None]
            line = sum(
                math.comb(degree, i) * (1 - t) ** (degree - i) * t**i * p
                for i, p in enumerate(control)
            )
        pieces.append(np.stack((line[:-1], line[1:]), axis=1))
        prev = pts[-1]
    lines = np.concatenate(pieces)
    return lines[np.any(lines[:, 0] != lines[:, 1], axis=1)]


def samples(lines, spacing):
    lengths = np.linalg.norm(lines[:, 1] - lines[:, 0], axis=1)
    counts = np.ceil(lengths / spacing).astype(int)
    if counts.sum() > 2_000_000:
        raise ValueError("Contour too large to sample. Check the scale and complexity of the icon.")
    idx = np.repeat(np.arange(len(lines)), counts)
    t = (np.arange(len(idx)) - (np.cumsum(counts) - counts)[idx]) / counts[idx]
    start, end = lines[idx, 0], lines[idx, 1]
    step = (end - start) / counts[idx, None]
    points = start + (end - start) * t[:, None]
    return points, points + step, (lengths / counts)[idx]


def distances(lines, target):
    # Sample both boundaries against segments, not just the other path's vertices.
    start, end, weight = samples(lines, STEP)
    a, b, _ = samples(target, 0.1)
    index = shapely.STRtree(shapely.linestrings(np.stack((a, b), axis=1)))
    _, distance = index.query_nearest(
        shapely.points(start), return_distance=True, all_matches=False
    )
    distance[distance < 1e-12] = 0  # Ignore roundoff when interpolating identical edges.
    return start, end, weight, distance


# Use a common scale for both runs, independent of the largest outlier.
LIMITS = [0.0001, 0.001, 0.005, 0.01, 0.05, 0.1]
COLORS = ["#8595a5", "#2573b8", "#008e89", "#91a800", "#e2ac00", "#ef6816", "#db1a3e"]


def xy(point):
    return f"{point[0]:.6f},{point[1]:.6f}"


def heat_layer(root, name, start, end, distance):
    group = layer(root, name, fill="none", **{"stroke-width": "0.065", "stroke-linecap": "round"})
    bins = np.searchsorted(LIMITS, distance, side="right")
    # Merge adjacent samples with the same color, retaining bends and contour breaks.
    delta = end - start
    breaks = (
        np.any(abs(start[1:] - end[:-1]) > 1e-9, axis=1)
        | np.any(abs(np.diff(delta, axis=0)) > 1e-10, axis=1)
        | (bins[1:] != bins[:-1])
    )
    cuts = np.r_[0, np.flatnonzero(breaks) + 1, len(start)]
    runs = [[] for _ in COLORS]
    for i, j in itertools.pairwise(cuts):
        runs[bins[i]].append(f"M{xy(start[i])}L{xy(end[j - 1])}")
    for color, runs_in_bin in zip(COLORS, runs):
        if runs_in_bin:
            ET.SubElement(group, "path", d="".join(runs_in_bin), stroke=color)


def finish_heatmap(root, output, maximum, name, point):
    if maximum > 0:
        ET.SubElement(
            layer(root, "Maximum"),
            "circle",
            cx=str(point[0]),
            cy=str(point[1]),
            r="0.24",
            fill="none",
            stroke="#222222",
            **{"stroke-width": "0.04"},
        )
    legend = layer(root, "Deviation (px)", **{"font-size": "0.42", "font-family": "sans-serif"})
    for i, (color, low) in enumerate(zip(COLORS, [0, *LIMITS])):
        x = i * 3.5
        ET.SubElement(legend, "rect", x=str(x), y="24.8", width="3", height="0.18", fill=color)
        ET.SubElement(legend, "text", x=str(x), y="25.6").text = f"≥ {low:g}"
    ET.SubElement(
        legend, "text", x="0", y="26.45"
    ).text = f"Max {maximum:.6f} px · {name} ({xy(point)})"
    ET.ElementTree(root).write(output)


def contours(a, b, output=None):
    root = None
    if output is not None:
        root = ET.Element(
            "svg",
            xmlns="http://www.w3.org/2000/svg",
            viewBox="-1 -1 26 28",
            width="780",
            height="840",
        )
    left, right = edges(a), edges(b)
    measurements = []
    for name, source, target in [("Source", right, left), ("Candidate", left, right)]:
        start, end, weight, distance = distances(source, target)
        if root is not None:
            heat_layer(root, name, start, end, distance)
        i = distance.argmax()
        measurements.append((distance, weight, name, start[i]))
    distance, weight, name, point = max(measurements, key=lambda item: item[0].max())
    maximum = distance.max()
    if root is not None:
        finish_heatmap(root, output, maximum, name, point)
    values = np.concatenate([m[0] for m in measurements])
    weights = np.concatenate([m[1] for m in measurements])
    order = values.argsort()
    p95 = values[order[np.searchsorted(np.cumsum(weights[order]), 0.95 * weights.sum())]]
    return {
        "max": maximum,
        "mean": np.average(values, weights=weights),
        "p95": p95,
        "at": point.tolist(),
        "boundary": name,
    }
