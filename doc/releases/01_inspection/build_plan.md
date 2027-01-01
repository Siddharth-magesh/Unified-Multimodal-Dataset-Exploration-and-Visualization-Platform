# Version 1 build plan

**[Release 01](README.md) · Local build followed by an invited online trial.** Begin with one working path through the product, prove access on both providers early, then expand coverage in separate changes. See the [technical plan](../../research/technology/v1_recommendation.md) and [decisions D16–D22](../../coordination/decisions.md). This plan records no authorization to spend, deploy or download a dataset.

## P03 · Multi-file ZIP exploration on 2026-12-31

The [archive review](archive_exploration.md) verifies ZIP directories, exact selections, blocked entries and bounded reads on Hugging Face and Kaggle. The next proposed milestone is B04. Sign-in and larger requested samples remain unimplemented.

## P03 · Automatic images and linked records on 2026-12-31

The [image preview review](image_previews.md) covers JPEG, PNG and WebP thumbnails, explicit record links, missing pictures and transfer limits. Both providers yielded a gallery and a linked sample outside the catalogue.

## P03 · ZIP and GZIP on 2026-12-31

The [compressed preview review](compressed_previews.md) verifies single-file ZIP and GZIP reads, including Kaggle downloads that wrap a selected file in a ZIP. Transfer details separate compressed and expanded sizes.

## P03 · Automatic previews outside the catalogue on 2026-12-31

The [automatic preview review](automatic_previews.md) covers public file selection, permissions, inferred types, linked charts and bounded reads from both providers. B04 remains a separate milestone.

## P03 · Plain text and public file overviews on 2026-12-31

The [live review](plain_text.md) covers numbered UTF-8 lines, filters and handling incomplete data. Links outside the record catalogue can display public file metadata on both providers. The next review extended file lists to eligible records.

## P03 · Parquet on 2026-12-31

The [Parquet review](parquet.md) covers two files on both providers, including changing rows and columns, comparing exact editions and enforcing transfer limits. Sixteen backend checks and ten offline browser workflows passed. The following review added plain text and public listings.

## P03 · JSON Lines on 2026-12-31

The [JSON Lines review](jsonl.md) verified two large public files, one per provider. Each automatic preview read the first 256 KiB plus metadata. The local explorer shows complete records, field types, text lengths and nested values. Edition links reproduced the samples. Fourteen backend checks and nine offline browser workflows passed. The next review covered Parquet.

## B03 · Connected views on 2026-12-31

The owner requested the frontend design skills and B03. The [local explorer](../../../README.md) now filters category bars, numeric ranges, document lengths, records and pictures together. A tile represents one sample row. Labeled buttons support keyboard selection. B03 replaces the B01 ECharts pie with native SVG and HTML so both the example and live previews share the same controls.

The [review and measurements](connected_views.md) include eight public previews, one metadata-only source, ten backend checks and seven browser workflows. P03 subsequently verified [edition links](source_review.md) for the reviewed versions. Additional formats remain open. B04 has not started.

## B02 · Live preview checks on 2026-12-31

The owner requested tests on real, large datasets. [Live results and rights review](live_results.md) cover two Hugging Face samples, three Kaggle samples and a metadata-only listing. The [local app](../../../README.md) displays provider identity, revision, available selections and bytes read. The reader checks exact addresses, versions, terms and transfer limits. Both URL methods worked on all six reviewed links.

Eight backend checks and six browser workflows passed offline, including rejection of unsafe range responses, invalid destinations, changed revisions and shortened text. The live checks remain separate. The [launch review](source_review.md) still needs more examples. In particular, a derived class name cannot prove that an independent caption belongs to a picture.

## B01 · Local verification on 2026-12-31

The owner requested B01. The [local explorer and verification commands](../../../README.md) use Python 3.12, Django 5.2.20 and Django Ninja 1.8.0 with a React and TypeScript interface built by Vite. TanStack Table handles sorting. ECharts drew the original topic chart. The message histogram uses buttons for keyboard access. The browser validates the local response with Zod. B01 uses no database, remote files, accounts or paid services.

| Check | Observed result |
| --- | --- |
| Django test suite | Two checks passed. Unsupported links and selections were rejected, the response prevented storage and the 100 rows had the expected topic counts. |
| Production interface build | TypeScript and Vite completed. Rollup reported two warnings about comment placement in Zod. |
| Five Playwright workflows in Chrome | Paste and prefix identified both providers without external requests. Chart and keyboard filters, sorting, captions, dialog focus, split changes, phone layout, clearing and recovery passed. |
| Delayed response | Held back a training response until after Test loaded. All six test rows remained active with topic labels withheld. |
| Visual review | Inspected 1440 and 390 pixel widths. The filtered gallery showed four image references across three requests with one unavailable. Checked the dialog at 320, 768 and 990 pixels without horizontal overflow. |

All records are invented. The local results provide no evidence of live permissions, remote download performance or safe processing of untrusted files. See [provider cases](source_review.md) for later evidence. No invited user study has run.

## What the first working screen demonstrates

Use an invented collection of support messages. Open the same selection by paste or [prefix](../../product/journeys/dataset_links.md). The example below shows the result after selecting the missing category. All numbers are illustrative.

```text
Support Topics                        Example data · Revision 4 · Training
100 rows previewed out of 100,000 reported by publisher · First rows
Topics in the preview                 Selected rows · 7 of 100     Clear
Billing       █████████████████  51   Request A · Two screenshots
Delivery      ██████████████     42   Request B · Picture unavailable
Missing       ██                  7   Request C · One thumbnail
                                      Show all 7
How this was calculated                Analyze more
```

Show **7 of 100 previewed requests** with missing topics. Never describe this as 7% of the collection. Three requests reference four images. Request A has two screenshots, B has one that fails and C has one thumbnail. Preserve the caption on B. Requests D through G have no attachments. All seven messages remain selectable by keyboard. Clearing the filter restores 100 rows without another source request.

A student can explain one example. An engineer can inspect missing labels. A data scientist can check the denominator. A researcher can identify the edition, split and method. Use the [four tasks](../../product/people_and_goals.md) during review.

## First development sessions

Start with the smallest path that a reader can finish. Give B01 example links such as `https://huggingface.co/datasets/mosaic-demo/support-topics` and `https://www.kaggle.com/datasets/mosaic-demo/support-topics`. These strings are local examples only. Display **Example data** throughout. Do not contact either provider or substitute these records for an arbitrary real dataset.

| Session | Work to finish | How to check the result |
| --- | --- | --- |
| B01.1 · Open an example | Send a pasted URL and the equivalent path under the local MOSAIC address through the same Django Ninja validation. Preserve provider identity and return the invented revision and split choices to React. | Each pair of routes selects the same provider and example. An unsupported link gets a clear message. The browser and server make no external dataset requests. |
| B01.2 · Explore the sample | Show the publisher's reported total alongside the 100 actual records. Derive the chart from those records. Make filtering, inspection and clearing available by keyboard. | Select the missing group, confirm seven rows and inspect A, B and C. Sort the rows and check caption placement. Clear the filter without fetching the sample again. |
| B01.3 · Recover safely | Switch from training to a test split with withheld labels while an earlier response is pending. Show why counts are unavailable. Clear temporary state on exit. | Finish the older response last. No training counts, messages or pictures reappear. Reopening the application shows no saved history. Repeat on a narrow screen. |

Use the [acceptance examples](acceptance.md) as the source for the invented records. The sign-in flow and larger sample belong to B04. Keep the preview usable without a working account or a placeholder purchase action.

## Work in order

| Step | Deliverable | Demonstrate before moving on |
| --- | --- | --- |
| B01 · Local working example | One typed browser and server flow using invented responses for both provider link shapes. Paste and prefix share the same selection logic. Show the topic chart, rows, text and image associations above. | Both entry points select the same edition. Select seven, lose one image, clear and switch splits while a response is late. Verify counts, focus and selection. No provider requests, real accounts or paid services. |
| B02 · Prove actual access | Review permission for small public examples. Prioritize Kaggle file access and Hugging Face shortened fields. Check linked pictures on each provider before investing in more views. | For each, record what an anonymous request can read, the exact edition, bytes, limits, failures and rights in the [source review](source_review.md). If an archive requires a full download or consent, stop and record the gap. |
| B03 · Connect the views | Implement the permitted readers incrementally. Cover standalone tables, text, pictures and linked records for both sources. | Show missing counts, category bars, numeric distributions, document lengths and a gallery with available labels and dimensions. Filters preserve the original record links. Test a restricted source and a selection that is too large. |
| B04 · Extend analysis | Apply the chosen sign-in and analysis rules. Explain the proposed sample, allowance and possible limits before starting work. | Declining leaves the preview intact. A retry cannot count twice. A cancelled task stops and releases its files. Unsupported work has a clear explanation. |
| B05 · Prepare the trial | Check accessibility, speed, cleanup, privacy, support and a way to revert the deployment. If hosting is approved, rehearse with a small invited group across all audiences. | Record actual results for [acceptance](acceptance.md) and [milestones](milestones.md). Verify all eight provider cases independently before launch. Document costs, unresolved risks, support owner and stop procedure. |

B01 is a first demonstration. Keep the release open through the remaining work. A permitted description is useful when access fails, but cannot pass an exploration case. Keep search, comparisons between datasets, uploads, browser extensions and generated answers outside this build.

## What passes between the browser and server

1. **Open.** A page visit serves the interface. When the page is active, submit a recognized provider, owner, dataset and supported selection to the server. Both entry points use the same validation. A link preview bot must never spend an allowance.
2. **Resolve.** Confirm the provider, edition, file or configuration and split. Keep the source URL and terms visible. Return available choices if ambiguous. Never silently replace a requested edition with the latest. Show only permitted details when access is restricted.
3. **Preview.** Return a request ID, selection, typed fields, sample method, rows, stable record references within that selection, thumbnail references, actual counts, known total if available and reasons for any gaps. Keep zero, unknown, unavailable and shortened values separate.
4. **Explore.** Use the returned sample for filters, sorting, record details and charts. Keep the unfiltered counts visible. Exclude shortened text from length calculations and say how many values were excluded. Mark individual pictures as unavailable without reordering records.
5. **Change or stop.** Cancel work for the previous selection and ignore late responses. Preserve the last valid selection on an error, visibly labeled. Release temporary files on success, failure, timeout and cancellation. Clean up abandoned work after restart.
6. **Analyze more.** Under the free trial, invited users sign in to MOSAIC only when requesting a larger sample. Keep the original selection on return and require explicit confirmation. Show why a limit was reached and what is still possible. Never ask for provider credentials.

## Initial limits

The project owner selected the automatic limits for records, thumbnails, incoming content and time, plus 1,000 records in total for a requested sample. Other values below are proposed limits for evaluation. Actual capacity is unmeasured. Apply the smallest applicable limit, including any stricter provider rule. Stop early and explain partial results. A whole dataset download never starts automatically.

| Budget per request | Automatic preview | Explicit larger sample |
| --- | --- | --- |
| Records and thumbnails | Up to 100 records and 12 thumbnails | Up to 1,000 records and 48 thumbnails |
| Total incoming content including metadata, files and images | 10 MiB | 50 MiB |
| Expanded file content | 32 MiB | 128 MiB |
| Elapsed time for the whole operation | 10 seconds | 30 seconds |

One MiB is 1,048,576 bytes. Count across the entire operation, including retries. Start with one file reader at a time, 512 MiB of memory for the reader, 160 MiB temporary disk, one decoded image at a time and 16 million pixels per source image. Limit thumbnails to 320 pixels on the longest edge. Stop untrusted processing if the environment cannot enforce the limits. Check each limit with invented inputs before using real data.

- **Inputs.** Accept canonical dataset pages and verified selection links on both providers. Start with CSV tables, one JSON record per line (JSONL), Parquet, plain text and JPEG, PNG and WebP images. Only pair records through explicit source references. Support a compressed file only when the selected content and expanded size can be bounded. Decline nested archives. Never interpret an unsupported file as an empty dataset.
- **Privacy.** Keep preview data in the active page only. Clear it on change or close. Prevent browser and shared cache storage of responses. Remove temporary server files when work ends. No saved dataset history or raw values in logs. For the invited trial, keep only necessary account and allowance information under [retention rules](../../data/storage/retention.md).
- **Trial.** Proposed local spend is zero in new services. Evaluate a daily allowance of five larger requests per invited reader, measured in UTC. The daily allowance is a proposal. Count successful requests once. Apply separate request and concurrency limits for abuse prevention. Confirm hosting costs, privacy terms, deletion periods and ownership before collecting account information or going online.

## How to judge the choices

Record environment, dependency versions, data shape, run count, timings, traffic, peak memory and leftover files. Repeat with a slow source, an oversized response, a changed split and two simultaneous readers. Compare direct counts and DuckDB against the same known answers. Measure the first load separately from repeated use.

Target visible feedback within one second and local filtering within 100 milliseconds on the reference machine. For 20 repeated local runs report the slowest result and the time within which 19 finished. For remote reads report source delays separately. A deadline is a point to stop work, never a claim that a useful result arrived.

Keep [checks that prevent real errors](../../agent/testing.md). Use a small calculation check for misleading counts, a provider boundary check for restricted or oversized reads and a browser journey for both URL methods, filtering and stale results. Reuse evidence across these checks. Keep provider availability and syntax-only jobs out of [required GitHub checks](../../agent/github_checks.md).
