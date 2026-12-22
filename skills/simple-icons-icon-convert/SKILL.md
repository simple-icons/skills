---
name: simple-icons-icon-convert
description: Convert an existing brand SVG into a single-path Simple Icons SVG with Singlepath. Use when preparing a new or replacement icon, choosing cutouts and gaps by region or checking the result against Simple Icons rules.
---

# Convert an SVG for Simple Icons

## Prerequisites

Use [Singlepath][singlepath] for SVG inspection, conversion, optimization and validation. Follow its Node.js setup instructions.

1. If `$singlepath` is installed, read its `SKILL.md`. Otherwise, use the `SKILL.md` in a local Singlepath checkout if available.
2. For a local copy, resolve scripts and references relative to that file. Follow its setup instructions if the runtime dependencies are missing.
3. Without a local copy, read the [Singlepath skill instructions][singlepath] and run its commands with `npx singlepath` in place of `node scripts/singlepath.ts`.

Follow Singlepath's [Simple Icons notes][notes]. Use absolute paths for the artwork and fresh outputs.

## Identify the mark and filename

Work on a copy of the supplied SVG. Keep its source URL when available. Follow the target checkout's [contribution guide][guide] for the standalone mark and trademark symbols. Prefer an official monochrome variant. Isolate the intended symbol from unrelated lettering or background artwork while preserving any definitions it needs. If several marks are plausible, resolve the choice before exporting.

Use the exact brand title. For an update, check the matching entry in `data/simple-icons.json` and honor any explicit `slug`. Without a slug, run `npm run get-filename -- "Brand Name"` from the Simple Icons checkout or follow the [filename rules][filename]. Check for collisions before replacing an icon. Keep drafts outside `icons/`. Write to `icons/<slug>.svg` only for a requested repository change.

## Convert with Singlepath

Run `inspect` first. Check `colors` and `translucent` for different opacity levels of the same paint. If inspection exits 2 solely because it found multiple paints, continue with conversion. Honor the user's requested treatment. For local changes, [edit a plan](#adjust-one-region). Without a requested treatment, omit `--strategy` to let Auto choose.

Use `--profile simple-icons` and the exact unescaped brand name as `--title` for `analyze`, `convert` and `candidates`. Use the same profile for `validate`. With `convert`, use `-o` and `--preview` to save the SVG and comparison PNG. Read the JSON report from stdout.

Report the selected `strategy` and any Cutout `color` or Gap `gapMode` and `gap`. For Mixed or an edited plan, read `regions` and describe which features stay solid, become holes or gain separation. Use each region's `gap` when present and the shared `gap` otherwise. For Auto, include `auto.reason` and `auto.confidence`. Flag low confidence even on exit 0.

### Compare or override the selection

If the user wants alternatives or a distinctive detail is at risk, run `candidates` with `-o` pointing to a new directory. Compare `comparison.png` at 24 px and enlarged. Check `report.json` for skipped strategies and show alternatives if the choice remains ambiguous.

- **Union** keeps the silhouette. Check whether merging the paints hides an interior mark.
- **Cutout** removes selected paints. Check whether a faint layer completes the outline. Repeat `--color` for each exact paint key, for example `--strategy cutout --color 'currentColor@0.2'`.
- **Gap** separates visible shapes. Auto compares both placements at a default width of 0.5 units. To reproduce a choice, pass both settings, for example `--strategy gap --gap 0.5 --gap-mode layered`. Layered preserves the foreground. Centered shares the gap between adjacent shapes.
- **Mixed** is available when at least two disconnected multicolor regions need different treatments or gap placements. Keep the mark together. Use `--strategy mixed --gap 0.5` for a shared width. Mixed chooses the paints and placements, so omit `--color` and `--gap-mode`. If the mark does not qualify, Auto and `candidates` omit Mixed and an explicit request exits 2.

If effects or missing geometry prevent faithful conversion, identify the affected detail and obtain an expanded vector source. Follow the [AI usage policy][ai] and avoid generating or tracing replacement brand artwork.

### Adjust one region

Use a [conversion plan][plan] for local overrides even if Auto chose a single strategy. A global Cutout removes a paint everywhere. A local Cutout removes every occurrence within the selected connected region.

1. Run `analyze` with `-o plan.json`. Find the region by its `box` in source coordinates and its `paints`.
2. Edit only the region's `strategy` and settings. Each region takes one treatment. For `union`, keep all paints. For `cutout`, list exact local paint keys in the `color` array, removing at least one and keeping at least one. For `gap`, set `0 < gap < 24` and choose `centered` or `layered` for `gapMode`.
3. Run `convert` with `--plan plan.json`. Omit `--strategy`, `--monochrome`, `--color`, `--gap` and `--gap-mode`. Regenerate the plan if the SVG text or profile changes, including when switching from Simple Icons Standard to Singlepath.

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
[plan]: https://github.com/LitoMore/singlepath/blob/main/references/cli.md#edit-a-conversion-plan
[quality]: https://github.com/simple-icons/skills/blob/main/references/icon-quality.md
[ai]: https://github.com/simple-icons/simple-icons/blob/develop/CONTRIBUTING.md#ai-usage-policy
