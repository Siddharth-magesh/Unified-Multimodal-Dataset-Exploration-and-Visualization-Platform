# Release 08 · Research links and dataset origins

**Proposed outcome.** A researcher can follow a dataset to the work that uses it and distinguish direct evidence from a possible connection. Reuse source identities from [01](../01_inspection/README.md) and [02](../02_discovery/README.md), and overlap observations from [03](../03_comparison/README.md).

## Milestones

1. **Define claims.** Separate “cites”, “trains on”, “evaluates on”, “derived from”, “mirrors” and “may overlap”. Agree on the evidence each requires.
2. **Discover related work.** Review permitted links from dataset pages, model descriptions, papers, benchmarks, code repositories, Kaggle notebooks and experiment reports.
3. **Resolve identities.** Match publisher, identifier, revision and date. Keep ambiguous titles, forks and unverified editions distinct.
4. **Inspect evidence.** Show who made a claim, where to check it, when it was observed and which version it covers. Let users follow the chain back to its source.
5. **Handle correction.** Preserve contradictory accounts with their evidence. Define how to report an error, revisit broken links and withdraw a false claim.
6. **Trial and release.** Review ambiguous, missing and conflicting examples with a person familiar with the research. Measure incorrect links as well as useful discoveries.

## Release evidence

A paper that only cites a dataset is never listed as training on it. A notebook using one revision cannot establish use of every edition. A derivative with changed labels retains its own identity. Review the [evidence rules](../../analysis/relationships.md).

## Limits and recovery

Start with explicit, traceable references. Keep suggestions separate from confirmed uses. When a reference disappears, preserve a permitted historical observation with a warning or withdraw it if it cannot be shown safely.
