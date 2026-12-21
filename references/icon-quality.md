# Icon quality guidelines

## Path complexity

Prefer the simplest path that faithfully represents the mark. Assess each contour, even when the icon matches the source exactly. There is no universal point limit or acceptable difference rate.

### Identify redundant nodes

Inspect anchors on the contour and Bézier handles separately. A smooth arc made of dozens of short lines may need just a few anchors and handles. A serrated edge may need every corner. Look for intermediate points on straight lines, clusters of tiny segments and repeated curve joins with little change in direction.

Check the corresponding region in the original. Outlining a stroke or cutting a gap can legitimately add nodes. If the original is already dense, look for a cleaner official vector and verify that it depicts the same variant. Even an official export may have flattened curves into short segments. Keep the original as a reference when testing a cleanup.

### Evaluate a simpler path

1. On a copy, replace only the suspect run with a line, an elliptical arc or a few Bézier curves. Preserve corners, smooth joins and extrema that determine the bounds.
2. Compare both versions against the same unchanged reference at 24 px and enlarged. Check the edited area for changes to tangents, stroke widths, gaps and holes. Verify the size and center again.
3. Weigh the reduction in anchors and handles against any new differences. When measurements are available, check the area difference and where the maximum contour deviation occurs. A tiny area change can still close a narrow gap.

Prefer the simpler version when it removes redundant nodes with negligible impact on the affected feature. If a fit rounds a distinctive corner or alters a cutout, shorten the fitted section or retain the nodes that preserve that detail.
