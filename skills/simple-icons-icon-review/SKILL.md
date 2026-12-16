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

Use Inkscape on PATH and `uv` (or Python 3.10+ with Pillow). Pass the candidate first:

```sh
uv run scripts/compare.py /path/to/candidate.svg /path/to/source.svg
```

The script measures the drawing bounds, fits **only the source** proportionally to 24 units and centers it at (12, 12). It prints the candidate's actual bounds and the paths of two files in a new temporary directory.

- Inspect `diff.png` at full resolution. Red is extra candidate coverage, blue is missing coverage and gray is overlap. Divide pixel coordinates by 100 to locate features in the 24 × 24 viewBox. Check bounds separately for overflow beyond the page.
- Use `overlay.svg` to confirm suspect edges. The gray source layer sits above the black candidate. Toggle layers in Inkscape or use Outline display mode at high zoom to check contours, joins and cutouts.

Check the source alignment before attributing a difference to the PR. Look for systematic shifts, distorted proportions, altered corners, missing holes and stray segments. Confirm small discrepancies with path coordinates or the vector overlay. Antialiasing, rounding and intentional monochrome gaps can produce colored edges. The reported areas are approximate and have no automatic pass threshold.

## Check the submission and report

Check the PR's lint result or run `npm run svglint:base -- icons/<slug>.svg` in a trusted Simple Icons checkout with matching metadata and installed dependencies. Use the [upstream rules][lint] for exact tolerances. Check the single minified path, role, title, namespace, viewBox, slug and metadata. Verify the proposed hex against the official primary color. If the primary color is a gradient, check its midpoint per the [color guidelines][color].

If reproducing an optimization problem, keep the reference unoptimized. Run the project's SVGO on a separate copy and compare again. For curve drift, try higher precision or a node at the curve extremum, then recheck size and centering.

Lead with actionable discrepancies and their locations, or say which checks found no issue. Identify the reviewed revision and source, link both local artifacts, and separate intentional adaptations from defects and unresolved questions. If asked for a GitHub review, draft concise feedback supported by the comparison. A visual match alone does not establish permission to redistribute a logo.

[faq]: https://github.com/simple-icons/simple-icons/discussions/9351
[guide]: https://github.com/simple-icons/simple-icons/blob/develop/CONTRIBUTING.md#adding-or-updating-an-icon
[color]: https://github.com/simple-icons/simple-icons/blob/develop/CONTRIBUTING.md#color-guidelines
[lint]: https://github.com/simple-icons/simple-icons/blob/develop/svglint.config.mjs
