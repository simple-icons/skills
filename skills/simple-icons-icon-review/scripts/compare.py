# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow>=10", "skia-pathops>=0.9", "svgelements>=1.9.6", "numpy>=2", "shapely>=2.1"]
# ///
"""Compare an unchanged Simple Icons candidate with an isolated source mark."""

import argparse
import io
import json
import math
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

import pathops
from PIL import Image, ImageChops, ImageOps
from svg_metrics import FLATNESS, INKSCAPE, STEP, areas, contours, drawing

SVG = "http://www.w3.org/2000/svg"
SODIPODI = "http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd"
ET.register_namespace("inkscape", INKSCAPE)
SCALE = 100  # Samples per SVG unit
SHAPES = {"g", "path", "rect", "circle", "ellipse", "line", "polyline", "polygon"}
ATTRIBUTES = {
    "d",
    "x",
    "y",
    "x1",
    "y1",
    "x2",
    "y2",
    "points",
    "width",
    "height",
    "r",
    "rx",
    "ry",
    "cx",
    "cy",
    "transform",
    "fill",
    "fill-rule",
    "stroke",
    "stroke-width",
    "stroke-linecap",
    "stroke-linejoin",
    "stroke-miterlimit",
    "stroke-dasharray",
    "stroke-dashoffset",
    "opacity",
    "fill-opacity",
    "stroke-opacity",
    "display",
    "visibility",
}


def geometry(element, color):
    """Copy self-contained shapes only. Never embed a downloaded document verbatim."""
    tag = element.tag.removeprefix(f"{{{SVG}}}")
    if tag in {
        "title",
        "desc",
        "metadata",
        "defs",
        "linearGradient",
        "radialGradient",
        f"{{{SODIPODI}}}namedview",
    }:
        return None
    if tag not in SHAPES:
        raise ValueError(f"Isolate or flatten <{tag}> in a source copy before comparing")
    attrs = dict(element.attrib)
    for declaration in attrs.pop("style", "").split(";"):
        if declaration.strip():
            key, value = declaration.split(":", 1)
            attrs[key.strip()] = value.strip()

    node = ET.Element(tag)
    for key, value in attrs.items():
        if key in {"id", "class", "role", "color", "focusable"} or key.startswith(
            ("aria-", "data-", f"{{{INKSCAPE}}}", f"{{{SODIPODI}}}")
        ):
            continue
        if key not in ATTRIBUTES:
            raise ValueError(f"Unsupported {key!r} on <{tag}>. Flatten the artwork first.")
        if key in {"fill", "stroke"}:
            value = {"none": "none", "transparent": "none", "inherit": "inherit"}.get(
                value.strip().lower(), color
            )
        elif "%" in value or "url" in value.lower() or "\\" in value:
            raise ValueError(f"Resolve relative or referenced value of {key!r} first")
        node.set(key, value)
    for child in element:
        shape = geometry(child, color)
        if shape is not None:
            node.append(shape)
    return node


def layer(path, name, color, candidate=False):
    text = path.read_text(encoding="utf-8-sig")
    if "<!ENTITY" in text:
        raise ValueError("Resolve XML entities first")
    root = ET.fromstring(text)
    if root.tag not in {"svg", f"{{{SVG}}}svg"}:
        raise ValueError(f"{path} is not an SVG")
    if any(node.tag in {"style", f"{{{SVG}}}style"} for node in root.iter()):
        raise ValueError(f"Resolve stylesheets in {path} into presentation attributes first")
    if candidate:
        if root.get("viewBox", "").split() != ["0", "0", "24", "24"]:
            raise ValueError("Candidate must have viewBox 0 0 24 24. Check its canvas.")
        if (
            root.tag != f"{{{SVG}}}svg"
            or root.get("role") != "img"
            or set(root.attrib) != {"viewBox", "role"}
            or [item.tag for item in root] != [f"{{{SVG}}}title", f"{{{SVG}}}path"]
            or not root[0].text
            or set(root[1].attrib) != {"d"}
            or "\n" in text.strip()
        ):
            print("Warning: nonstandard candidate markup. Check upstream SVG lint.")

    # Use the source's own user coordinates, ignoring viewport padding and pixel dimensions.
    for key in ["viewBox", "width", "height", "preserveAspectRatio", "version"]:
        root.attrib.pop(key, None)
    root.tag = "g"
    group = ET.Element(
        "g", {"fill": color, f"{{{INKSCAPE}}}groupmode": "layer", f"{{{INKSCAPE}}}label": name}
    )
    group.append(geometry(root, color))
    return group


def document(*layers):
    svg = ET.Element("svg", xmlns=SVG, viewBox="0 0 24 24", width="24", height="24")
    svg.extend(layers)
    return ET.tostring(svg, encoding="utf-8")


def inkscape(group, *args):
    return subprocess.check_output(["inkscape", "--pipe", *args], input=document(group), timeout=30)


def bounds(group):
    x, y, w, h = map(float, inkscape(group, "-X", "-Y", "-W", "-H").split())
    if not all(map(math.isfinite, (x, y, w, h))) or min(w, h) <= 0:
        raise ValueError("No measurable artwork")
    return x, y, w, h


def silhouette(group):
    png = inkscape(
        group,
        "--export-area-page",
        "--export-type=png",
        "--export-filename=-",
        f"--export-width={24 * SCALE}",
    )
    mask = Image.open(io.BytesIO(png)).convert("RGBA").getchannel("A")
    if not mask.getbbox():
        raise ValueError("Empty drawing on the 24 × 24 canvas")
    return mask


def difference(candidate, source, output):
    common = ImageChops.darker(candidate, source)
    result = ImageOps.colorize(common, "white", "#d4d8df")
    for a, b, color in [(candidate, source, "#e52b3d"), (source, candidate, "#0065dc")]:
        result.paste(color, (0, 0, *result.size), ImageChops.subtract(a, b))
    result.save(output)


def fit(bounds):
    x, y, w, h = bounds
    scale = 24 / max(w, h)
    return f"translate(12 12) scale({scale}) translate({-x - w / 2} {-y - h / 2})"


def compare(folder, path, reference, *, heatmap):
    area = areas(path, reference, folder / "diff.svg")
    deviation = contours(path, reference, folder / "deviation.svg" if heatmap else None)
    print(f"\n{folder}")
    print(
        f"Extra {area['extra']:.6f}, missing {area['missing']:.6f}, total {area['total']:.6f} px²"
    )
    print(f"Diff {area['diff_ratio']:.6%}, IoU {area['iou']:.6%}")
    print(
        f"Deviation (px): mean {deviation['mean']:.6f}, P95 {deviation['p95']:.6f}, "
        f"max {deviation['max']:.6f} on {deviation['boundary']} at "
        f"({deviation['at'][0]:.6f}, {deviation['at'][1]:.6f})"
    )
    return {"area": area, "deviation": deviation}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("source", type=Path)
    parser.add_argument(
        "--heatmap", action="store_true", help="Also render deviation.svg in both views"
    )
    args = parser.parse_args()
    candidate = layer(args.candidate, "Candidate", "#000000", candidate=True)
    source = layer(args.source, "Source", "#aaaaaa")
    original = bounds(candidate)
    x, y, w, h = original
    print(f"Candidate: {w} × {h}, center ({x + w / 2:g}, {y + h / 2:g}), origin ({x}, {y})")
    if min(x, y) < -0.001 or max(x + w, y + h) > 24.001:
        print("Warning: candidate extends beyond the page. The PNG only compares visible pixels.")
    source_bounds = bounds(source)
    source.set("transform", fit(source_bounds))
    w, h = source_bounds[2:]
    print(f"Fitted source: {24 * w / max(w, h):g} × {24 * h / max(w, h):g}, center (12, 12)")
    folder = Path(tempfile.mkdtemp(prefix=f"{args.candidate.stem}-review-"))
    (folder / "overlay.svg").write_bytes(document(candidate, source))
    difference(silhouette(candidate), silhouette(source), folder / "diff.png")
    print(f"Review files: {folder}")
    reference, source_points = drawing(document(source))
    path, candidate_points = drawing(document(candidate))
    points = {"candidate": candidate_points, "source": source_points}
    for name, counts in points.items():
        print(
            f"{name.title()}: {counts['anchors']} anchors, "
            f"{counts['bezier_controls']} Bézier controls"
        )
    report = {
        "candidate_bounds": original,
        "source_bounds": source_bounds,
        "points": points,
        "sample_step": STEP,
        "flatness": FLATNESS,
    }
    report["original"] = compare(folder, path, reference, heatmap=args.heatmap)
    candidate.set("transform", fit(original))
    aligned = folder / "aligned"
    aligned.mkdir()
    (aligned / "overlay.svg").write_bytes(document(candidate, source))
    aligned_path, _ = drawing(document(candidate))
    report["aligned"] = compare(aligned, aligned_path, reference, heatmap=args.heatmap)
    (folder / "report.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    try:
        main()
    except (
        ET.ParseError,
        pathops.PathOpsError,
        KeyError,
        TypeError,
        ValueError,
        OSError,
        subprocess.SubprocessError,
    ) as error:
        raise SystemExit(f"Cannot compare: {error}") from error
