# Release 02 · Find datasets across sources

**Proposed outcome.** A student looking for labeled short messages can search more than one repository, understand which ones responded and open a useful candidate. This needs the inspection flow and source identity established in [01](../01_inspection/README.md).

## Milestones

1. **Learn the search language.** Collect real task descriptions, ambiguous terms, common filters and searches with no good answer. Agree what a useful result means before comparing approaches.
2. **Review search permissions.** Check whether Hugging Face and Kaggle permit searching and displaying listings, independently of opening a known link. Use the [source review](../../data/sources/onboarding.md) to assess result quality, limits, freshness and comparable fields.
3. **Present a combined catalogue.** Preserve original titles, providers, versions and known access terms. Explain search order and where coverage ends. Keep similar listings separate until relationships are supported.
4. **Filter and recover.** Support filters that have a trustworthy meaning, such as source, task and language. Show unknown values separately. Preserve the query during a timeout, retry or page change.
5. **Open and return.** The same dataset reached through a result or a link must show the same identity and selection. Returning to results should preserve the previous search.
6. **Trial and launch.** Compare successful searches with the user's existing workflow. Review response times, source load and cost. Rehearse disabling one provider while others remain usable.

## Release evidence

- A query with useful candidates on both sources produces traceable results. A query with no matches across responding sources is distinct from an incomplete search.
- Two identical titles remain distinguishable. Filtering by known license terms does not quietly include unknown terms.
- If one provider fails, people can name the missing source and still inspect an available result.

## Limits and recovery

Start with keyword search and reviewed filters. Defer model-based ranking to [09](../09_semantic_search/README.md). Decide whether live search, an approved local index or a combination meets the [source constraints](../../data/sources/candidates.md). If a provider changes its rules, withdraw its affected results and explain reduced coverage.
