# Next work

**P03 · File formats and field types.** On 2026-12-31 [edition links](../releases/01_inspection/source_review.md) reproduced the reviewed Fashion-MNIST samples on both providers. An unavailable edition stops without substituting another version.

On 2026-12-31 Codex verified [JSON Lines previews](../releases/01_inspection/jsonl.md) from both providers. One preview read 256 KiB of a 29.53 GB file on Hugging Face and returned 22 records. Another read 256 KiB of a 62.49 GB file on Kaggle and returned 45 records.

Codex verified [Parquet selection](../releases/01_inspection/parquet.md) on both providers on 2026-12-31. The default 100 flight records, the default weather sample and a five-row selection across two groups matched across providers. Last-row reads also passed.

Codex verified [plain-text samples and public file overviews](../releases/01_inspection/plain_text.md) on both providers on 2026-12-31. A 64 KiB file range yielded 100 complete lines from TinyStories and 40 from Simple English Wikipedia. Four additional dataset pages outside the catalogue yielded file lists without content reads.

Codex verified [automatic record previews](../releases/01_inspection/automatic_previews.md) on 2026-12-31. The same Iris records appeared on both providers. Public links outside the catalogue also yielded text, JSONL and selected Parquet columns. Unknown terms, sensitive content and unsupported storage stopped record display.

Codex verified [ZIP and GZIP previews](../releases/01_inspection/compressed_previews.md) on 2026-12-31. Four live files yielded 100 records each. The initial reader stopped at 52 bytes on a multi-file ZIP. The later directory reader opened that archive.

Codex verified [automatic images and linked records](../releases/01_inspection/image_previews.md) on both providers on 2026-12-31. Four live galleries and tables passed the browser checks. A fifth dataset demonstrated that the time limit can reduce thumbnail coverage while keeping the records.

Codex verified [multi-file ZIP exploration](../releases/01_inspection/archive_exploration.md) on both providers on 2026-12-31. A 539 MB Census ZIP yielded 1,368 file choices. A 335 MB Kaggle ZIP matched all five listed files. Both readers switched between tables without a full download.

**Suggested next step · B04 sign-in and advanced analysis.** Start by defining how an invited reader signs in locally and returns to the same preview. Keep guest previews open. Show the proposed sample size and allowance before requesting more data. Declining must leave the preview intact. The trial has no billing. Hosting remains a separate decision.

| ID | Work and current position | Depends on | Evidence to close it |
| --- | --- | --- | --- |
| B04 · Proposed | Sign-in and requested analysis for invited readers. | B03, D15, D17–D22 | [Build plan](../releases/01_inspection/build_plan.md) and [trial rules](../product/subscriptions.md). |
| P03 · Multi-file ZIP verified locally | Search the directory, select a file, recheck the edition and preview a bounded sample. | D11, D14, D20 | [Live archive measurements](../releases/01_inspection/archive_exploration.md). |
| P03 · In progress | Provider review by Codex. Check additional formats and field types before launch. | P01, D09–D14, D20 | [Eight cases](../releases/01_inspection/source_review.md) demonstrated on selected editions. Document the limits of any new operation separately. |
| P03 · Images verified locally | Preview eligible image collections and pair pictures with explicit references in records. | D09, D11, D14, D20 | [Live measurements, limits and missing pictures](../releases/01_inspection/image_previews.md). |
| P03 · Compressed samples verified locally | Inspect a single-file ZIP or a GZIP text prefix with bounded expansion. | D11, D14, D20 | [Measurements and refusal cases](../releases/01_inspection/compressed_previews.md). |
| P03 · Plain text verified | Number complete lines, preserve whitespace and filter by length or blank lines on both providers. | D11, D13, D20 | [Text examples and measurements](../releases/01_inspection/plain_text.md). |
| P03 · Automatic previews verified locally | Discover eligible files, infer fields, show sample charts and keep a usable overview on refusal. | D11, D13, D14, D20 | [Automatic samples and limits](../releases/01_inspection/automatic_previews.md). |
| P03 · Parquet verified | Read file metadata and selected columns for a requested row range. Show field types, automatic charts and sample sizes. | D11, D13, D20 | [Mirrored flight and weather files](../releases/01_inspection/parquet.md). |
| P03 · JSONL verified | Preview complete records, filter by field type and text length, inspect nested data and reproduce exact editions. | D11, D13, D20 | [Measured reads, permissions and limits](../releases/01_inspection/jsonl.md). |
| P03 · Edition links verified | Reviewed Hugging Face tree and commit links and Kaggle version links. | D11, D13, D20 | [Comparisons and unavailable versions](../releases/01_inspection/source_review.md). |
| B03 · Local views implemented | Connect filters, distributions, text, pictures and row details on reviewed editions. | B02, D09–D14, D20 | [Connected views and measurements](../releases/01_inspection/connected_views.md). |
| B02 · Complete | Verified provider samples and transfer limits on selected public editions with no full dataset downloads. | D11, D20 | [Live review and repeatable check](../releases/01_inspection/live_results.md). |
| P07 · Complete | Implemented B01 with local examples for both provider URL formats. | P05, P06 | [Run the example and checks](../../README.md). Verified the seven matching requests, three visible images, one unavailable image, recovery and late responses. |
| P04 · Before hosting | D21 and D22 set privacy and trial direction. Check actual costs, host, allowance, record deletion, support and stop procedure. | P02, P03 | Approved operating terms, named support owner and measured [costs](../research/hosting/costs_and_limits.md). |
| P01 · Complete | Establish the first task and audiences. | D07, D08 | [Four audience tasks](../product/people_and_goals.md). |
| P02 · Scope settled | Guest preview, signed-in free trial, larger samples and automatic views. Validate usability with all four audiences during the trial. | P01, D13–D19 | [Inspection journey](../product/journeys/inspect_a_dataset.md) and [trial behavior](../product/subscriptions.md). |
| P06 · Server chosen | Use Django and Django Ninja. Verify supporting libraries during setup. | P01, D09–D16 | [Stack comparison](../research/technology/v1_recommendation.md) and D16. |
| P05 · Local scope defined | Use invented records first. Revisit the real input list after P03. | P02, P06 | [Build plan](../releases/01_inspection/build_plan.md) and [acceptance examples](../releases/01_inspection/acceptance.md). |

## Using this queue

Move the active item to the top as work advances. Add an owner, status, evidence link and smallest next step for work that is underway. Mark a blocked item with what would unblock it. Finish independent work when possible.

If the first task changes, revise the [release order](../releases/README.md) and its dependencies before refining later milestones. Keep the IDs attached to the same questions so old decisions stay understandable.
