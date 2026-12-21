---
name: simple-icons-icon-convert
description: Convert an existing brand SVG into a single-path Simple Icons SVG with Singlepath. Use when preparing a new or replacement icon, choosing a monochrome treatment and checking the resulting file against Simple Icons rules.
---

# Convert an SVG for Simple Icons

## Prerequisites

Use [Singlepath][singlepath] with Node.js 22.18 or later for SVG inspection, conversion, optimization and validation.

1. If `$singlepath` is installed, read its `SKILL.md`. Otherwise, use the `SKILL.md` in a local Singlepath checkout if available.
2. For a local copy, resolve scripts and references relative to that file. Follow its setup instructions if the runtime dependencies are missing.
3. Without a local copy, read the [Singlepath skill instructions][singlepath] and run its commands with `npx singlepath` in place of `node scripts/singlepath.ts`. If the npm release rejects constant opacity on a shape, fill, stroke or group, retry the original SVG with a current Singlepath checkout before requesting new artwork.

Follow Singlepath's [Simple Icons notes][notes]. Use absolute paths for the artwork and fresh outputs.

## Identify the mark and filename

Work on a copy of the supplied SVG. Keep its source URL when available. Follow the target checkout's [contribution guide][guide] for the standalone mark and trademark symbols. Prefer an official monochrome variant. Isolate the intended symbol from unrelated lettering or background artwork while preserving any definitions it needs. If several marks are plausible, resolve the choice before exporting.

Use the exact brand title. For an update, check the matching entry in `data/simple-icons.json` and honor any explicit `slug`. Without a slug, run `npm run get-filename -- "Brand Name"` from the Simple Icons checkout or follow the [filename rules][filename]. Check for collisions before replacing an icon. Keep drafts outside `icons/`. Write to `icons/<slug>.svg` only for a requested repository change.

## Convert with Singlepath

- Inspect the source first. Override Singlepath's generic examples with `--profile simple-icons` for `candidates`, `convert` and `validate`. Pass the unescaped brand name with `--title` for candidates and conversion. Include `--preview` when converting.
- For duotone artwork, check `colors` and `translucent` in the inspection report. Treat different opacity levels of the same color as separate paints. Check whether a faint layer completes the outline before removing it.
- For multiple paints without a specified treatment, compare Singlepath's drafts at icon size. Check whether a cutout should form a hole or whether both shapes need to remain visible. Show the alternatives if the choice remains ambiguous.
- For Cutout, pass each selected key from `colors` in a separate quoted `--color` argument, for example `--strategy cutout --color 'currentColor@0.2'`. For Gap, start at 0.5 units on the 24-unit canvas and carry both `--gap` and `--gap-mode` through to export.
- If effects or missing geometry prevent faithful conversion, identify the affected detail and obtain an expanded vector source. Follow the [AI usage policy][ai] and avoid generating or tracing replacement brand artwork.

## Simplify the path

Follow the [icon quality guidelines][quality] (`../../references/icon-quality.md` in a full checkout). Prefer the simplest path that preserves the mark. Judge each contour by its detail, even if the original already has many nodes.

Inspect the draft for redundant straight segments and dense runs along smooth curves. If the source has the same issue, check for a cleaner official vector of the same variant. Try a line, arc or a few Bézier curves on a separate draft. Compare both drafts against the original at 24 px and enlarged. Keep the simpler fit only if any added drift is negligible and distinctive details survive. Regenerate the preview after edits.

## Verify the saved SVG

1. Validate the final file with Singlepath. Check the decoded brand title and single-line markup with one unstyled path. Confirm that the artwork keeps its proportions, is centered at (12, 12), touches two opposite sides and stays inside the 24 × 24 canvas. Investigate clipping warnings even on a passing result.
2. Compare the preview with the original mark at 24 px and enlarged. Making translucent regions solid can increase `alphaDifference` even when the outline is exact. Union can hide an interior symbol even when the difference is zero. Check holes, thin strokes, disconnected pieces and intentional gaps. Repeat the checks after any cleanup.
3. From a configured Simple Icons checkout, run `npm run svglint:base -- /absolute/path/to/icon.svg` on the actual output. If the title is missing from the data file, report that separately from path errors. Leave metadata unchanged for SVG-only requests.

Return the SVG and preview paths, explain any deliberate changes and report visual findings, Singlepath validation and repository lint separately. Identify skipped checks. For a contribution, flag the need for human approval before submission and AI disclosure in the PR.

[guide]: https://github.com/simple-icons/simple-icons/blob/develop/CONTRIBUTING.md#adding-or-updating-an-icon
[filename]: https://github.com/simple-icons/simple-icons/blob/develop/CONTRIBUTING.md#6-name-the-icon
[singlepath]: https://github.com/LitoMore/singlepath/blob/main/SKILL.md
[notes]: https://github.com/LitoMore/singlepath/blob/main/references/simple-icons.md
[quality]: https://github.com/simple-icons/skills/blob/main/references/icon-quality.md
[ai]: https://github.com/simple-icons/simple-icons/blob/develop/CONTRIBUTING.md#ai-usage-policy
