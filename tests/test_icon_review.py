"""End-to-end checks. Run with python3 -m unittest discover -s tests."""

import json
import math
import os
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/simple-icons-icon-review/scripts/compare.py"


class IconReviewTest(unittest.TestCase):
    def compare(self, path, artwork, *, heatmap=False):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            candidate = folder / "candidate.svg"
            source = folder / "source.svg"
            candidate.write_text(
                '<svg role="img" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">'
                f'<title>Example</title><path d="{path}"/></svg>'
            )
            source.write_text(f'<svg xmlns="http://www.w3.org/2000/svg">{artwork}</svg>')
            subprocess.run(
                ["uv", "run", SCRIPT, candidate, source] + (["--heatmap"] if heatmap else []),
                env={**os.environ, "TMPDIR": tmp},
                check=True,
                stdout=subprocess.PIPE,
            )
            (output,) = folder.glob("candidate-review-*")
            self.assertTrue((output / "diff.png").is_file())
            for directory in [output, output / "aligned"]:
                ET.parse(directory / "overlay.svg")
                diff = ET.parse(directory / "diff.svg").getroot()
                labels = [g.get("{http://www.inkscape.org/namespaces/inkscape}label") for g in diff]
                self.assertEqual(labels, ["Overlap", "Extra", "Missing"])
                deviation = directory / "deviation.svg"
                self.assertEqual(deviation.exists(), heatmap)
                if heatmap:
                    ET.parse(deviation)
            return json.loads((output / "report.json").read_text())

    def test_shift_includes_overflow_and_alignment_removes_shift(self):
        result = self.compare(
            "M1 6h24v12H1Z", '<g transform="translate(40 5)"><rect width="80" height="40"/></g>'
        )
        area = result["original"]["area"]
        self.assertAlmostEqual(area["extra"], 12)
        self.assertAlmostEqual(area["missing"], 12)
        self.assertAlmostEqual(area["diff_ratio"], 24 / 300)
        self.assertAlmostEqual(result["original"]["deviation"]["max"], 1)
        self.assertAlmostEqual(result["aligned"]["area"]["iou"], 1)
        self.assertAlmostEqual(result["aligned"]["deviation"]["max"], 0)

    def test_missing_hole(self):
        result = self.compare(
            "M0 0H24V24H0Z",
            '<path fill-rule="evenodd" d="M0 0h24v24H0zM10 10h4v4h-4z"/>',
            heatmap=True,
        )
        area = result["original"]["area"]
        self.assertAlmostEqual(area["extra"], 16)
        self.assertAlmostEqual(area["missing"], 0)
        deviation = result["original"]["deviation"]
        self.assertEqual(deviation["boundary"], "Source")
        self.assertAlmostEqual(deviation["max"], 10)
        self.assertAlmostEqual(deviation["p95"], 10)
        self.assertAlmostEqual(deviation["mean"], 160 / 208, places=4)

    def test_redundant_curves_can_match_a_rectangle_exactly(self):
        result = self.compare(
            "M0 0C2 0 4 0 6 0S10 0 12 0Q15 0 18 0T24 0V24H0Z",
            '<rect width="24" height="24"/>',
        )
        self.assertEqual(result["points"]["candidate"], {"anchors": 7, "bezier_controls": 6})
        self.assertEqual(result["points"]["source"], {"anchors": 4, "bezier_controls": 0})
        self.assertAlmostEqual(result["original"]["area"]["diff_ratio"], 0)

    def test_quadratic_replaces_a_dense_polyline_with_minor_drift(self):
        # Sample the same parabola at 128 intervals to simulate a flattened export.
        points = " ".join(f"{24 * i / 128},{12 * (i / 64 - 1) ** 2}" for i in range(129))
        result = self.compare("M0 12Q12 -12 24 12V24H0Z", f'<path d="M{points}V24H0Z"/>')
        self.assertEqual(result["points"]["source"], {"anchors": 131, "bezier_controls": 0})
        self.assertEqual(result["points"]["candidate"], {"anchors": 4, "bezier_controls": 1})
        self.assertAlmostEqual(result["original"]["area"]["diff_ratio"], 0.00002441, places=7)
        self.assertAlmostEqual(result["original"]["deviation"]["max"], 0.00073, places=5)

    def test_circle_and_overlapping_fills(self):
        result = self.compare(
            "M0 0H24V24H0ZM24 12A12 12 0 1 0 0 12A12 12 0 1 0 24 12Z",
            '<rect width="16" height="24"/><rect x="8" width="16" height="24"/>',
        )
        self.assertEqual(result["points"]["candidate"], {"anchors": 6, "bezier_controls": 0})
        self.assertEqual(result["points"]["source"]["anchors"], 8)
        area = result["original"]["area"]
        self.assertAlmostEqual(area["missing"], math.pi * 144, places=3)
        self.assertAlmostEqual(area["extra"], 0, places=4)

    def test_stroke_and_scale(self):
        result = self.compare(
            "M2 2H22V22H2ZM7 7V17H17V7Z",
            '<rect x="3" y="3" width="18" height="18" fill="none" stroke="black" stroke-width="6"/>',
        )
        self.assertEqual(result["points"]["source"]["anchors"], 4)
        area = result["original"]["area"]
        self.assertAlmostEqual(area["extra"], 12**2 - 10**2)
        self.assertAlmostEqual(area["missing"], 24**2 - 20**2)
        self.assertAlmostEqual(area["total"], 220)
        self.assertAlmostEqual(result["aligned"]["area"]["total"], 0, places=4)
