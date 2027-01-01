# Release 04 · Image annotations and comparisons

**Proposed outcome.** A researcher can check whether the correct objects are marked, identify inconsistent annotations and compare collections with compatible labels. This extends the image previews and linked records in [01](../01_inspection/README.md) and the comparisons in [03](../03_comparison/README.md).

## Milestones

1. **Define what each mark means.** Distinguish labels for a whole image from boxes, outlines or points marking individual objects. Establish which image and edition each mark refers to.
2. **Choose supported annotations.** Check rights, coordinate units, orientation, missing labels and size limits. Define a readable alternative to each overlay.
3. **Measure coverage.** Distinguish unreviewed images from reviewed images with no objects. Count marked objects separately from images and records.
4. **Inspect annotations.** Check orientation, resizing and box coordinates. Explain unsupported annotations. Inspect a class from a chart and verify its gallery records.
5. **Profile and compare.** Review dimensions, aspect ratios, classes, missing pairings and unreadable files. Extend [comparison](../03_comparison/README.md) when both sides use compatible definitions.
6. **Trial and release.** Review large and damaged files, keyboard navigation, memory limits, permission changes and user understanding of the labels.

## Release evidence

Use a rotated image with two marked objects and verify alignment after resizing. Compare two collections where one marks every object and the other marks only the largest. A difference in object counts must carry that qualification. Follow the [image review cases](../../analysis/views/images_and_pairs.md).

## Limits and recovery

Start with reviewed formats and supplied annotations. Defer generated captions and visual similarity to later evaluation. If rendering becomes unsafe or expensive, stop media reads and retain permitted descriptions and counts.
