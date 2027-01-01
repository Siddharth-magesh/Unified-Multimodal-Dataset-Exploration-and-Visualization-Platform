# Release 01 · Automatic record previews

On 2026-12-31 UTC, Codex tested public dataset pages outside the [catalogue](../../../mosaic/live/catalog.py) using the local Windows build, Python 3.12 and Chrome. These observations cover anonymous, temporary inspection. They do not authorize a hosted trial or establish rights to redistribute a dataset.

## Try it

1. Start the [local explorer](../../../README.md). Open [Hugging Face Iris](http://127.0.0.1:8101/huggingface.co/datasets/scikit-learn/iris) or [Kaggle Iris](http://127.0.0.1:8101/www.kaggle.com/datasets/uciml/iris). Each page has a single eligible data file. Select a species to filter the rows. Open a row for all six fields.
2. Open [US flights](http://127.0.0.1:8101/www.kaggle.com/datasets/samuelpombourcq/us-flight-delays-and-cancellations-2025-2026). Select **Preview** next to `flights.parquet`. Use **Edit sample** to change columns and row numbers, or **Browse files** to inspect another file.
3. Try [OpenScience](http://127.0.0.1:8101/huggingface.co/datasets/nvidia/OpenScience). Choose `OS-Q2.5-32B-10.jsonl`. Compare lengths and inspect the original fields. The first complete records can differ from the rest of the file.
4. Open [IMDb](http://127.0.0.1:8101/huggingface.co/datasets/stanfordnlp/imdb). Its license label is `other`. Inspect the files and the reason records were withheld. **Transfer details** should show zero sample bytes.

## How the reader decides

- The [link rules](../../product/journeys/dataset_links.md) still apply. The catalogue takes precedence, including its existing restrictions and version checks. For other links, the server extracts the provider and dataset identifiers and builds the API requests. No dataset code runs.
- Check the current public edition each time. Require public, ungated access and recognized terms. An approved dataset license cannot override a restricted file. Refuse uncertain or conflicting terms. Never supply credentials or accept conditions on a reader's behalf.
- Offer up to 100 listed files. A complete list with one eligible record file starts a preview. If only eligible pictures are available, it opens a gallery. Multiple record choices or a partial list require an explicit choice. Recheck the edition and exact file name before reading. Unsupported formats, supporting documents, suspicious paths and tiny files stay out of the selection.
- A file is a candidate until the provider confirms the exact partial response and the reader verifies its structure. If a check fails after listing, show the reason and retain the overview when possible. Report bytes consumed by an unsuccessful check separately. A hard timeout or an unavailable provider can stop the entire request.
- Read only through a verified Hugging Face file redirect or a Kaggle storage path for the same dataset ID and selected file. Kaggle's public version number goes in the download request. The storage service uses a separate internal number. All ranges must have the same destination path, file size and entity tag. For record files, reject responses that offer the full file, a different byte range or an unsupported archive. See [ZIP and GZIP previews](compressed_previews.md) and [multi-file ZIP exploration](archive_exploration.md) for the supported layouts.

## Display permission and privacy

The automatic policy accepts explicit [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) and [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) labels. The interface links to the source, publisher's listing, edition and terms, and identifies the selected sample and calculated charts. The source page remains the reference for the publisher's credits. Additional terms, ambiguous labels and other licenses require a separate review. Existing individually reviewed editions retain their original credits and rules.

The reader checks available metadata, file names, field names, nested JSON keys and displayed values for signs of sensitive content, including contact information and credentials. It withholds the whole sample on a match. This limited screening can miss private data and can reject harmless content. A license label cannot verify ownership, consent, every source attribution or restrictions written elsewhere. Review these uncertainties and the [provider rules](source_review.md) again before broader access. No data is sent to a model. Samples and their charts are temporary. Search across repositories, permanent storage, redistribution and bulk analysis remain unverified.

See [automatic image previews](image_previews.md) for the separate limits on reading whole small pictures, matching same-edition paths and accounting for thumbnails in transfer details.

## What is read

| Format | Partial read and verification | Views |
| --- | --- | --- |
| CSV and TSV | Up to 64 KiB. UTF-8 header with 2–128 distinct columns. Check row widths and keep complete quoted records. | Repeated labels, numeric distributions, long text lengths, sortable columns and all fields in row details. |
| JSONL and NDJSON | Up to 256 KiB. One UTF-8 object per complete line. Preserve nested values, missing fields and nulls. Up to 128 distinct top-level keys. | Field types, categories, numeric distributions and text lengths where available. |
| TXT | Up to 64 KiB. Preserve complete UTF-8 lines, spaces and blank lines. | [Line reader and table](plain_text.md). |
| Parquet | Read the header and footer, then selected columns from the first group by default. Choose up to four columns, preferring a label and a number. Support flat scalar fields including dictionary-encoded text. | [Column and row selection](parquet.md), types, counts and distributions. |

Text formats read at most half of a small file. A final record cut off by the byte limit is excluded. CSV and TSV assume the first record names the columns. The reader infers types from the sample, preserving original strings and leading zeros. It can recognize numbers, dates, timestamps, booleans, text, empty and mixed fields. Charts describe the sample. A missing total stays unknown unless the Parquet index supplies one.

The limits per request are 100 records, 10 MiB of response bodies including metadata, 10 seconds and a 512 MiB reader process. Provider metadata is limited to 512 KiB per response. Parquet has a 4 MiB footer limit, up to two row groups and a 32 MiB limit for expanded columns. A selection that would require the whole file is refused.

## Live measurements

The last column includes metadata fetched again at selection time. For Parquet, the file bytes read include the index and the selected column chunks. **List first** is the separate initial request on datasets with several choices. A dash indicates one automatic request. Times are for the preview request.

| Provider, publisher and exact edition | Terms | Selected file | File size in bytes | Records | List first in bytes | File bytes read | Total bytes and time |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| [Hugging Face · scikit-learn/iris](https://huggingface.co/datasets/scikit-learn/iris/tree/0bda0ce801be0fa2f464ff845a9d5ceae99aad7d) | CC0 | `Iris.csv` | 5,107 | 77 | — | 2,553 | 4,140 in 1.55 s |
| [Kaggle · uciml/iris](https://www.kaggle.com/datasets/uciml/iris/versions/2) | CC0 | `Iris.csv` | 5,107 | 77 | — | 2,553 | 7,909 in 1.75 s |
| [Hugging Face · Imperius/ru-classic](https://huggingface.co/datasets/Imperius/ru-classic/tree/7434b8c493ec7b4d7ab78c9c6c39ed9ab932cdf2) | CC0 | `corpus_clean.norm.txt` | 910,421,439 | 100 | 13,306 | 65,536 | 78,842 in 1.72 s |
| [Hugging Face · nvidia/OpenScience](https://huggingface.co/datasets/nvidia/OpenScience/tree/7bd0437e4756f761768fe7e5cebeaa75480a4fd6) | CC BY 4.0 | `OS-Q2.5-32B-10.jsonl` | 42,277,342,429 | 26 | 2,792 | 262,144 | 264,936 in 1.66 s |
| [Hugging Face · nvidia/OpenMathReasoning](https://huggingface.co/datasets/nvidia/OpenMathReasoning/tree/d3d08664755704f422af97d43a7ff0ded4bd95df) | CC BY 4.0 | `data/additional_problems-00000-of-00001.parquet` | 26,105,718 | 100 | 57,517 | 477,577 | 535,094 in 3.05 s |
| [Kaggle · samuelpombourcq / US flights](https://www.kaggle.com/datasets/samuelpombourcq/us-flight-delays-and-cancellations-2025-2026/versions/1) | CC0 | `flights.parquet` | 313,903,459 | 100 | 17,676 | 637,513 | 655,189 in 3.67 s |

The two Iris samples matched in memory, including inferred fields. Their small size makes metadata a significant part of the total. Kaggle's flights index identified 40 fields and 11,730,351 rows. The default request read 69,274 index bytes and 568,239 column bytes. A separate five-row request for two columns used 94,405 bytes overall. Selecting `flights_sample.csv` on the same edition returned 100 rows from 65,536 bytes of an 89,497,807-byte file.

The anonymous [IMDb listing](https://huggingface.co/datasets/stanfordnlp/imdb/tree/e6281661ce1c48d982bc483cf8a173c1bbeb5d31) used 4,271 metadata bytes. The [Shakespeare plays CSV](https://www.kaggle.com/datasets/guslovesmath/shakespeare-plays-dataset/versions/1) led to a ZIP and stopped before reading archive content in this original check. The later [ZIP reader](compressed_previews.md) returned 100 rows. A [CommonGlot file](https://huggingface.co/datasets/CommonGlot/udhr_plus/tree/74dd351716c733c8dfd344a078ab6f15477b76e7) triggered the sensitive-content check. The reader counted 163,411 file bytes and returned no records. A match calls for review and can be a false positive.

## Repeat the checks

```powershell
.\.venv\Scripts\python.exe manage.py test mosaic
npm.cmd --prefix web test
.\.venv\Scripts\python.exe -m mosaic.live.check --automatic
```

Only the last check needs public internet access. It prints measurements and public identifiers. If a provider changes its edition, license or storage, investigate before updating the expected behavior. The separate [catalogue checks](../../../README.md) still apply.

The browser checks covered both entry methods, switching files, filtering, row details, transfer counts, Parquet edits and screen widths from 320 to 1360 pixels. TSV and refusal cases also use invented examples. Live coverage remains limited to the observed combinations. Image associations and additional licenses need further review. A second reader should reproduce the results before launch.
