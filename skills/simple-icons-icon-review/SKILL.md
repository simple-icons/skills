---
name: simple-icons-icon-review
description: Review a Simple Icons PR or local SVG for visual fidelity, path complexity, sizing and centering. Verify source URLs and brand colors in data/simple-icons.json and prepare Inkscape overlays.
---

# Review a Simple Icons SVG

Follow the [maintainers' comparison workflow][faq] and the current [contribution guide][guide]. Work on copies. Keep the review in the conversation unless the user asks to publish it.

## Get the candidate and the original

Run commands relative to this skill's directory. For a PR, read its description, previous review comments and linked issue for the chosen variant, source and intentional changes. Use the PR number or URL with Python 3 and authenticated GitHub CLI:

```sh
python3 scripts/fetch.py 15222
```

The script reads changed icons and `data/simple-icons.json` at the printed head SHA without checking out the branch. It prints local paths and metadata for each icon and uses curl to download commit-pinned GitHub SVG sources. For local files, skip fetching. Compare each candidate separately.

1. Verify the exact mark against the brand's official asset or guidelines. If the source is a page, locate the download, inline SVG or header asset. For a generic homepage, also look for the same mark in the brand's official repositories. Save a local copy and record the URL and variant. For an update, the old Simple Icons SVG can explain a change but cannot establish fidelity to the brand.
2. Inspect the original before recoloring. Prefer an official monochrome version. Isolate the mark from text, padding shapes and unrelated elements in a working copy. Preserve intentional holes, proportions and required trademark symbols. White shapes on colored backgrounds may need Boolean subtraction to become holes. Document deliberate gaps used to separate colors.
3. If the source relies on CSS, masks, clips, clones, transparent paint or other effects, resolve them into plain vector geometry and verify the result against the original. The helper recolors fills and strokes, including gradients. It cannot infer negative space or reconstruct missing styles. For a raster-only reference, compare visually at the same scale and state the precision limit. If no reliable source is available, report what could be checked and which asset is missing.

## Review `data/simple-icons.json`

Check the entry at the reviewed revision for every changed icon, even when the JSON diff omits the field or the entire file. For a local SVG, use the matching checkout's entry if available. Flag missing entries in a checkout and state when metadata is unavailable for a standalone SVG. Check `title` against the brand's spelling and SVG title, and verify the filename and any explicit `slug`.

- **`source`** Follow the [source guidelines][source]. If the brand's official GitHub repository contains the same variant, verify the file at the upstream commit's full 40-character SHA. Recommend replacing a generic homepage or branch URL with the verified file permalink (`https://github.com/<owner>/<repo>/blob/<sha>/<path>`). Treat the change as optional when the existing page is valid. Keep a branding page when it supplies the artwork. For a website-only source, link to a page displaying the mark.
- **`hex`** Check the official primary color independently of the artwork URL. Inspect the original before recoloring, since the comparison output loses the brand colors. Follow the [color guidelines][color] for a primary gradient's calculated midpoint. If no primary color is specified, explain the choice of primary web color or dominant logo color. Use six uppercase hex digits without `#`. If the color comes from elsewhere, cite that evidence and check that the PR description credits it. Flag conflicting evidence instead of guessing a correction.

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

## Assess path complexity

Follow the [icon quality guidelines][quality] (`../../references/icon-quality.md` in a full checkout). Judge whether each contour needs its nodes, even when the difference rate is zero. Prefer the simplest faithful path without imposing a fixed point limit.

Read `points` in `report.json` for candidate and source. The script counts anchors and Bézier control points separately, including implied handles on smooth curves. It converts basic shapes to paths before counting, then approximates arcs, expands strokes and merges fills for comparison. A stroked source and its outlined equivalent can have very different counts.

1. Use Inkscape's Node tool to locate redundant collinear nodes or dense runs along smooth curves. If the source shares the problem, check for a cleaner official vector of the same variant.
2. Test a simpler fit on a copy. Rerun `compare.py` against the unchanged reference. Compare point counts, difference rates and maximum deviations. Inspect the edited region in both difference overlays and at 24 px. Recheck size and centering.
3. Recommend simplification when the reduction is worthwhile and any added deviation is negligible for that feature. Give the location, proposed edit and measured trade-off. Explain which details require extra nodes when a fit distorts the mark. Label untested suggestions as tentative.

## Check the submission and report

Check the PR's lint result or run `npm run svglint:base -- icons/<slug>.svg` in a trusted Simple Icons checkout with matching metadata and installed dependencies. Use the [upstream rules][lint] for exact tolerances. Check the single minified path, role, title, namespace and viewBox.

If reproducing an optimization problem, keep the reference unoptimized. Run the project's SVGO on a separate copy and compare again. For curve drift, try higher precision or a node at the curve extremum, then recheck size and centering.

Lead with actionable discrepancies and their locations, or say which checks found no issue. Identify the reviewed revision and source. Report `source` and `hex` separately even when the geometry matches. For each suggested JSON change, give the current value, exact replacement and supporting evidence. Include these suggestions in any requested GitHub review draft.

Report the point counts and whether the contour detail justifies them. Compare the original and aligned difference rates and maximum deviations, and point to the most useful local files. Separate intentional adaptations from defects and unresolved questions. A visual match alone does not establish permission to redistribute a logo.

[faq]: https://github.com/simple-icons/simple-icons/discussions/9351
[guide]: https://github.com/simple-icons/simple-icons/blob/develop/CONTRIBUTING.md#adding-or-updating-an-icon
[quality]: https://github.com/simple-icons/skills/blob/main/references/icon-quality.md
[source]: https://github.com/simple-icons/simple-icons/blob/develop/CONTRIBUTING.md#source-guidelines
[color]: https://github.com/simple-icons/simple-icons/blob/develop/CONTRIBUTING.md#color-guidelines
[lint]: https://github.com/simple-icons/simple-icons/blob/develop/svglint.config.mjs
