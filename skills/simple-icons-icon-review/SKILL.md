---
name: simple-icons-icon-review
description: Review a Simple Icons pull request or local icon SVG against its official source. Use for visual fidelity, path differences, sizing, centering, and preparing Inkscape overlays for maintainers.
---

# Review a Simple Icons SVG

Follow the [maintainers' comparison workflow][faq] and the current [contribution guide][guide]. Work on copies. Keep the review in the conversation unless the user asks to publish it.

## Get the candidate and the original

Run commands relative to this skill's directory. For a PR, read its description, previous review comments and linked issue for the chosen variant, source and intentional changes. Use the PR number or URL with Python 3 and authenticated GitHub CLI:

```sh
python3 scripts/fetch.py 15222
```

The script reads changed icons and `data/simple-icons.json` at the printed head SHA without checking out the branch. It prints local paths and metadata for each icon and uses curl to download commit-pinned GitHub SVG sources. For local files, skip fetching. Compare each candidate separately.

1. Verify the exact mark against the brand's official asset or guidelines. If the source is a page, locate the download, inline SVG or header asset. Save a local copy and record the URL and variant. For an update, the old Simple Icons SVG can explain a change but cannot establish fidelity to the brand.
2. Inspect the original before recoloring. Prefer an official monochrome version. Isolate the mark from text, padding shapes and unrelated elements in a working copy. Preserve intentional holes, proportions and required trademark symbols. White shapes on colored backgrounds may need Boolean subtraction to become holes. Document deliberate gaps used to separate colors.
3. If the source relies on CSS, masks, clips, clones, transparent paint or other effects, resolve them into plain vector geometry and verify the result against the original. The helper recolors fills and strokes, including gradients. It cannot infer negative space or reconstruct missing styles. For a raster-only reference, compare visually at the same scale and state the precision limit. If no reliable source is available, report what could be checked and which asset is missing.

## Compare the shapes

Use Inkscape on PATH and `uv`, which resolves the Python dependencies declared in the script. Pass the candidate first:

```sh
uv run scripts/compare.py /path/to/candidate.svg /path/to/source.svg
```

The script fits the source proportionally to 24 units and centers it at (12, 12). The main directory preserves the submitted geometry. The `aligned/` directory repeats the comparison after applying the same fitting procedure to a copy of the candidate. This isolates residual shape changes without stretching either axis. Use the original for size and centering findings.

- Start with `overlay.svg` and `diff.svg` in Inkscape. The overlay places the gray source above the black candidate. Toggle layers or switch to Outline display mode to check joins and cutouts.
- Inspect the filled differences directly in `diff.svg`. Red shows extra candidate area and blue shows missing area. Hide the gray Overlap layer to see only the differences. Compare with `aligned/diff.svg` to isolate shape changes. The difference rate is (extra + missing) / union, equivalent to 1 − IoU. Skia measures filled paths in square viewBox units, including off-page geometry.
- Read `report.json` for both sets of metrics. Ratios are fractions in JSON and percentages in terminal output. Distances are sampled in both directions from each boundary to the nearest segment on the other. Mean and P95 are weighted by contour length. The maximum estimates the symmetric Hausdorff distance. Samples are at most 0.002 px apart on flattened contours, so confirm fine differences against the original curves.
- Cross-check unexpected results with the original `diff.png`, a separate Inkscape rendering at 100 pixels per unit clipped to the page. If vector analysis fails, use the available overlay and PNG, explain the limitation and omit unverified metrics.

Only add `--heatmap` if the user asks for a contour heatmap. It writes `deviation.svg` in both directories. The same measurements are available in the default report.

Check source alignment, intentional gaps and required cutouts before attributing differences to the PR. A large drop after fitting suggests placement or scale matters. A small area can still hide a missing hole or spike. Arc conversion and floating-point path operations introduce some error. Use the measurements to guide inspection without an automatic pass threshold.

## Check the submission and report

Check the PR's lint result or run `npm run svglint:base -- icons/<slug>.svg` in a trusted Simple Icons checkout with matching metadata and installed dependencies. Use the [upstream rules][lint] for exact tolerances. Check the single minified path, role, title, namespace, viewBox, slug and metadata. Verify the proposed hex against the official primary color. If the primary color is a gradient, check its midpoint per the [color guidelines][color].

If reproducing an optimization problem, keep the reference unoptimized. Run the project's SVGO on a separate copy and compare again. For curve drift, try higher precision or a node at the curve extremum, then recheck size and centering.

Lead with actionable discrepancies and their locations, or say which checks found no issue. Identify the reviewed revision and source. Compare the original and aligned difference rates and maximum deviations, and point to the most useful local files. Separate intentional adaptations from defects and unresolved questions. If asked for a GitHub review, draft concise feedback supported by the comparison. A visual match alone does not establish permission to redistribute a logo.

[faq]: https://github.com/simple-icons/simple-icons/discussions/9351
[guide]: https://github.com/simple-icons/simple-icons/blob/develop/CONTRIBUTING.md#adding-or-updating-an-icon
[color]: https://github.com/simple-icons/simple-icons/blob/develop/CONTRIBUTING.md#color-guidelines
[lint]: https://github.com/simple-icons/simple-icons/blob/develop/svglint.config.mjs
