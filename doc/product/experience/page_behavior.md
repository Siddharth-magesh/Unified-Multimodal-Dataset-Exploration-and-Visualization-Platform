# A consistent dataset page

[Decisions D14 and D17–D21](../../coordination/decisions.md) define the first preview, additional analysis and privacy. Use the [inspection journey](../journeys/inspect_a_dataset.md) to review designs.

## Agreed first preview

Use the same rule for [pasted and prefixed URLs](../journeys/dataset_links.md). Suppose a public image collection has training and test sets. A link to the collection gives no clue which one the reader wants. A supported link to the test set makes that choice explicit.

| Situation | First screen | Reason |
| --- | --- | --- |
| The link names the test set, or only one selection exists, and a small preview is permitted within limits | Show available details and structure. Load a small sample and suitable charts automatically. Identify the selection, method and actual sample size. | Readers can start exploring immediately. |
| The collection has several choices and the link selects none | Show available files or splits and let the reader choose. Then apply the same preview limits. | A preview of the first file could give the wrong impression of the whole collection. |
| Previewing a few examples could require reading a large archive | Show details, estimated size if known and any smaller permitted choices. | A short preview on screen can still require a large transfer. |
| The source requires approval | Show permitted public information and a link to the provider. | The [public access rule](../../releases/01_inspection/source_review.md) applies to both methods. |

### What the limits protect

Show available descriptions, files, field types and access information even when the examples cannot load. Never start a full dataset download or expensive analysis on page open. Require a user request for expensive work and keep access and resource limits in force.

Check the whole operation, including linked images. Limit automatic previews to **100 records, 12 thumbnails, 10 MiB and 10 seconds**. Apply stricter source limits when needed. Stop each type of read at its limit and report what was skipped. See [limits and examples](../../releases/01_inspection/build_plan.md).

For example, 100 rows may reference 100 pictures while the gallery loads only 12. Mark the other 88 as **not loaded**. Only those 12 previews can contribute observed image sizes, and a thumbnail cannot establish the original dimensions. A source with no image reference, a blocked image and a failed read each need a different explanation.

## Automatic views and larger samples

Choose a chart suited to each field and offer a readable table alongside it. Keep chart selections, matching rows and linked pictures together. Sorting, filtering and clearing operate on the existing sample without spending an allowance. A custom chart builder is outside V1.

If seven of the first 100 messages lack a topic, show the scope beside that count. The publisher's 100,000 training examples are a separate figure. A guest can filter all seven messages and inspect their details.

**Analyze more** offers invited readers a [free MOSAIC trial](../subscriptions.md). Explain how much more is available. Ask them to sign in and confirm the request before extending the sample to at most 1,000 records in total. Declining keeps the original preview and filters. A larger sample can still be biased. Show the actual count, selection method and limitations again. Never extrapolate an exact result for the whole split.

On close or replacement, discard the preview and filters. Do not save exploration history. Distinguish [temporary files](../../data/storage/retention.md) from the limited account information needed for trial access.

## Keep the reader oriented

| Area | Always make clear | When the user acts |
| --- | --- | --- |
| Identity | Dataset, publisher, source link, version or observation time, terms and access status | Make switching versions explicit and keep the old result separate. |
| Selection | Configuration, split, filters, preview size and selection method | Show what will change before a costly read. Reset incompatible filters and explain why. |
| Evidence | Publisher facts, computed results, estimates and model suggestions | Let users inspect the source, count or method behind a claim. |
| Examples | Original field names, types, units and linked media | A selected chart group opens the same records where permitted. State if the chart covers more data than the table. |
| Views | Appropriate charts with units, totals and an equivalent table or text summary | Make selections visible and reversible. A clear action returns to the original scope. |
| Limitations | Unsupported fields, missing terms, failed reads and uncertainty | Keep usable details visible and offer a safe next step. |

## Design the difficult states

- **Waiting.** Name the operation, show known progress and allow cancellation. Avoid fake percentages when the total is unknown.
- **Partial.** State exactly what arrived and which part remains unverified. Do not show a complete-looking conclusion during a partial read.
- **Empty.** Explain whether the chosen split has zero rows or a filter excluded everything. Offer to clear the filter.
- **Restricted or unavailable.** State the known reason without exposing private details. Link to the original source when safe.
- **Changed or out of date.** Show when the information was observed. Load a fresh result separately so readers can tell what changed.

## Accessibility review

Follow the main journey without a mouse. Verify that focus follows meaningful actions and returns after dialogs close. Announce loading, failures and result changes once. Use meaningful labels, visible focus, readable contrast and text alongside color.

Check a narrow screen, zoomed text and a screen reader. A chart needs the takeaway, units, scope and readable values. Give media deliberate playback controls, existing captions or transcripts when available, and a clear note when no equivalent exists. Never rely only on hovering, hearing or distinguishing colors.
