# Comparing datasets without misleading people

A difference is useful only if the reader can explain what was compared. Keep both [dataset references](../data/identity_and_history.md) visible. Allow a result of “cannot compare”.

## Check each layer

| Layer | Ask first | Show the user |
| --- | --- | --- |
| Purpose | Do both datasets describe the same task, population and collection period? | Why a difference might reflect collection choices. |
| Selection | Are the splits, filters and [sampling methods](../data/sampling.md) compatible? | Both observed counts and each limitation. |
| Fields | Do the names, meanings, data types, units and missing markers agree? | Proposed matches, conversions and unmatched fields. Keep original values available. |
| Labels | Can records have several labels? Did definitions change? | The grouping rule and its effect on the count. |
| Measurements | Do both sides use the same method, ranges and denominator? | Counts and proportions, common chart scales where valid and explicit exclusions. |
| Overlap | Which records can be lawfully matched, and what counts as equal? | The matching method, independent counts, repeated records, match count and uncertainty. |

## Worked examples

**Units.** One recording has a duration of 2 seconds and another 2,000 milliseconds. These are equal after conversion. If the second unit is missing, avoid drawing a conclusion from the numeric values.

**Counts and rates.** Dataset A has 20 missing labels among 100 records. Dataset B has 30 among 300. B has more missing labels. A has the higher rate, 20% versus 10%. Label the denominator and avoid claiming a population difference from unequal previews.

**Overlap.** Two reviewed selections contain 80 and 100 distinct permitted IDs, with 20 shared under a verified common identifier scheme. That is 25% of the first selection and 20% of the second. Reused local row numbers do not establish a match. Repeated IDs require separate accounting.

**Change over time.** A field vanishes in a new revision. Check for a renamed field, a new permission rule, a changed reader or missing files before reporting removal. Distinguish data changes from changes in calculation or sampling.

## When to stop

If records cannot be aligned, show independent profiles and the blocker. Avoid an overall quality score that hides conflicting evidence. Refer claims of copying, derivation or common ancestry to the [relationship review](relationships.md).
