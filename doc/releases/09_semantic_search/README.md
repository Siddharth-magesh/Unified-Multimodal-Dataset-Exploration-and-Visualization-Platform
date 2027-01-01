# Release 09 · Find data by meaning

**Proposed outcome.** A person searching for “requests for money back” can discover datasets described as “refund intent” and inspect why they were suggested. Compare against keyword search from [02](../02_discovery/README.md) and source evidence from [08](../08_relationships/README.md).

## Milestones

1. **Define relevance.** Assemble permitted task descriptions, examples with varied wording, languages and near misses. Ask reviewers to judge which results actually help.
2. **Establish a baseline.** Measure the existing search on the same questions, including searches with no good match. Set cost, speed and quality targets before comparing models.
3. **Try meaning-based retrieval.** Compare [model candidates](../../research/ai/model_candidates.md) on descriptions first. Extend to permitted records and linked media only after separate review.
4. **Explore similarity.** Show neighboring records, groups and a simplified chart of their relationships. Explain why close items can still differ and allow inspection of original evidence.
5. **Combine and explain.** Preserve exact identifier matches, access restrictions and explicit filters. Explain the signals behind a suggestion. Offer keyword-only results.
6. **Trial and release.** Run the [evaluation plan](../../research/ai/evaluation.md) for language gaps, false matches, cost, updates and removal. Rehearse switching models and withdrawing stale results.

## Release evidence

Show improved useful results for agreed tasks compared with the existing search. Check that look-alike tasks with different labels remain distinguishable, restricted records are absent and a removed record disappears from derived search data. No similarity score alone establishes duplication.

## Limits and recovery

Enable only data types and languages with evidence of benefit. Keep keyword search available during model outages, expensive workloads or index rebuilds. Defer free-form answers to [10](../10_questions/README.md).
