# Current phase

**Building Release 01 · Dataset exploration and visualization.** The [agreed starting point](../coordination/decisions.md) is a dataset URL. Machine learning engineers, data scientists, researchers and students will share one experience with several levels of detail.

| Item | Current position |
| --- | --- |
| Established | Long-term [vision](../../README.md), release-sized phases, Markdown planning, shared engineering rules and a location for large project files |
| Release 01 data | [Tables, text and images](../releases/01_inspection/README.md), separately and in linked records (D09) |
| Priority repositories | Hugging Face and Kaggle (D10). Fourteen reviewed dataset pages with previews across [B03](../releases/01_inspection/connected_views.md), [JSONL](../releases/01_inspection/jsonl.md), [Parquet](../releases/01_inspection/parquet.md) and [plain text](../releases/01_inspection/plain_text.md). Retail Product Vision is metadata only. |
| Provider access | Public data only, without provider authentication (D11). For restricted files show only permitted details and access instructions. |
| Launch coverage | Each provider must pass all four [exploration cases](../releases/01_inspection/source_review.md) independently (D12). B03 demonstrated each case on selected editions. Wider coverage and launch review remain open. |
| Opening a link | [Paste or prefix](../product/journeys/dataset_links.md) public dataset pages or exact current editions (D13). Links outside the catalogue support [automatic previews](../releases/01_inspection/automatic_previews.md) and file selection. The domain remains undecided. |
| First preview | [Automatic within limits](../product/experience/page_behavior.md) when the selection is clear and permitted (D14). Ask before expensive analysis. |
| Server | [Django and Django Ninja](../research/technology/v1_recommendation.md) for Version 1 (D16). |
| Subscription model | [MOSAIC’s own plans](../product/subscriptions.md). Free guest preview and free advanced trial for signed-in invitees. No V1 billing (D15, D17). |
| Depth and views | Automatic charts, linked filters, records and gallery. Invited readers may request up to 1,000 records in total (D18–D19). |
| Limits and privacy | 100 records, 12 thumbnails, 10 MiB and 10 seconds per automatic preview. Temporary exploration, no saved history (D20–D21). |
| Rollout | Local development followed by an invited online trial (D22). Hosting cost, domain and daily allowance need review. |
| Implementation | [B03](../releases/01_inspection/connected_views.md) connects charts, records, text and galleries. [P03](../releases/01_inspection/source_review.md) verified version links, JSONL, Parquet, plain text and automatic samples outside the catalogue on both providers. [Compressed samples](../releases/01_inspection/compressed_previews.md) cover Kaggle ZIP and Hugging Face GZIP. [Automatic image previews](../releases/01_inspection/image_previews.md) connect galleries and records on both providers. [Multi-file ZIP exploration](../releases/01_inspection/archive_exploration.md) passed on both providers. See [setup](../../README.md). |
| Immediate action | The [next proposed milestone](next_work.md) is B04, sign-in and larger samples for the invited trial. Keep guest previews available without an account. |

## When to advance

Keep the same limits for each newly reviewed edition. Verify the [required cases](../releases/01_inspection/source_review.md) before qualifying the release. Keep the B01 offline example separate from evidence of real provider support.

When a milestone changes, replace the table with the latest position, link evidence and identify the next unfinished item. Keep decisions in the [decision record](../coordination/decisions.md). Leave past release evidence with that release.
