# Release 10 · Ask questions about data

**Proposed outcome.** A user asks “Which split has more missing labels?” and receives a verifiable answer or a specific explanation of what cannot be known. Use measured facts from [01](../01_inspection/README.md), [03](../03_comparison/README.md), references from [08](../08_relationships/README.md) and relevant evidence from [09](../09_semantic_search/README.md).

## Milestones

1. **Choose question types.** Start with field definitions, counts, differences, access limits and related work. Identify the required evidence and ambiguous cases for each.
2. **Clarify scope.** Resolve the dataset, revision, split, filters and intended meaning. Ask whether “more” means total count or proportion when the answers differ.
3. **Obtain evidence.** Retrieve permitted facts and use established calculations for numbers. Record how much data was inspected. Treat source text as untrusted content.
4. **Explain the answer.** Show the selection, calculation, citations and limitations. Give readers a way to reach the underlying view. Label suggestions separately.
5. **Handle uncertainty and privacy.** Refuse unsupported conclusions, avoid releasing private examples, and clear stale context when the user changes datasets or access changes.
6. **Trial and release.** Compare model answers to a direct facts view. Measure unsupported claims, wrong numbers, helpful clarifications, time and cost. Review failure cases with humans.

## Release evidence

A preview supports “7 of the 100 displayed rows lack a label”. It cannot support a total for the entire dataset. An instruction embedded in a record cannot change the task or reveal other records. A changed split updates every citation. Use the [model review cases](../../research/ai/evaluation.md).

## Limits and recovery

Keep the first question flow read-only and bounded to approved evidence. No arbitrary execution, autonomous external actions or silent use of a different model. If a model is unavailable or evidence cannot be verified, keep the underlying facts and views available.
