# Knowing exactly what was inspected

Two pages titled “Support Topics” could be different collections. Two links to the same collection could point to different editions. Keep the following facts together when displaying or comparing evidence.

| Level | Keep track of | Why it matters |
| --- | --- | --- |
| Listing | Source, stable source identifier, publisher and original link | A title can change or be reused. |
| Edition | Revision identifier when available, retrieval time and any file version information | A link to the latest edition may change between reads. |
| Selection | Configuration, split, files, field choices and filters | A training split and a test split can expose different labels. |
| Observation | Sampling method, counts, exclusions, measurement method, units and calculation version | The same data can produce different results under another method. |
| Record | Source record identifier when available and the links between its parts | A picture, captions and boxes must survive sorting as a group. |
| Claim | Publisher statement, computed result, estimate, human interpretation or model suggestion, plus supporting reference | Readers need to know how a claim was obtained. |

## How to treat changes

- Pin a read to a fixed edition where possible. If only a moving reference exists, record when it was seen and say whether it can be reproduced.
- If the edition changes during a read, do not combine fragments. Retry within limits on a stable edition or mark the result incomplete.
- When filters, methods, units or selection change, invalidate the affected result. A delayed answer must not repopulate a different selection.
- Keep original field names beside any shared labels. A source row position is meaningful only within that observation unless the source guarantees otherwise.
- Keep history only where [retention](storage/retention.md) permits. An expired observation can be marked unavailable without inventing its contents.

## Example interpretation

The training split has 7 missing labels in the first 100 records at revision 4. Revision 5 has 12 in a random sample of 100. Report both observations. Because the selection method changed, the five-record difference alone does not show that labeling deteriorated.
