# Release 03 · Compare datasets and versions

**Proposed outcome.** A data scientist can explain how two candidates differ, whether a difference is meaningful and what remains unknown. Start with two dataset links inspected independently in [01](../01_inspection/README.md). [Search](../02_discovery/README.md) offers another way to choose them.

## Milestones

1. **Choose the comparison.** Support two sources or two revisions of one dataset. Keep each version, configuration, split, filter, time and selection method visible.
2. **Align fields.** Compare names, meanings, types, units, missing values and label definitions. Require review of uncertain matches. Preserve unmatched fields on each side.
3. **Compare evidence.** Show counts, proportions, ranges and distributions on a shared basis where justified. Explain any conversion. Separate changes in the files from changes in which rows were sampled.
4. **Investigate overlap.** Show the match rule, permitted record counts, exact matches, exclusions and uncertainty. Explain why two samples are insufficient to establish complete duplication.
5. **Inspect differences.** Let a user trace a difference to its source records where permitted. Preserve original values and allow them to undo a mapping.
6. **Review and release.** Exercise known equal, different and incompatible pairs. Observe whether users decline invalid comparisons. Assess the cost of reading two sources.

## Release evidence

A user compares seconds with milliseconds correctly, spots that a label changed meaning and recognizes when one side is sampled. A removed column and an unreadable column receive different explanations. The [comparison examples](../../analysis/comparisons.md) define additional cases.

## Limits and recovery

Keep historical comparison on demand. Leave scheduled rechecks for [11](../11_monitoring/README.md). Defer automatic merging and unsupported claims of common origin. If one side changes during a read, pause the affected comparison and retain only independently valid details.
