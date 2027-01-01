# Release 01 · JSON Lines previews

On 2026-12-31 UTC, Codex tested two large public files anonymously in the [local explorer](../../../README.md). JSON Lines (JSONL) stores one JSON value per line. MOSAIC supports uncompressed files with one object per line on the two reviewed editions below.

## What a preview read

| Provider and local preview | Selected file | File size in bytes | File bytes read | Metadata bytes read | Total bytes read | Complete records | Elapsed time |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [Hugging Face · Nemotron Math Proofs](http://127.0.0.1:8101/huggingface.co/datasets/nvidia/Nemotron-Math-Proofs-v1) | `data/lean.jsonl` | 29,525,155,225 | 262,144 | 2,106 | 264,250 | 22 | 1,344 ms |
| [Kaggle · UltraData Math L3 MSS](http://127.0.0.1:8101/www.kaggle.com/datasets/archlegend/udm-l3-mss) | `UDM-MSS.jsonl` | 62,493,005,527 | 262,144 | 10,473 | 272,617 | 45 | 1,656 ms |

Each row describes one request. Totals count the response bodies read by the server. They exclude network headers and separate checks. File sizes come from the provider listings and matched the partial responses. These are the first records in file order. The total record count, the rest of the file and how well the preview represents it remain unknown.

Both providers confirmed the exact interval `bytes 0-262143` with HTTP 206, the response code for partial content. MOSAIC checks the public listing, edition, license, destination, file size and interval. It rejects an ordinary full response before reading the body. It never retries with a full download. The file must be larger than 256 KiB. The [automatic preview limits](build_plan.md) still apply to the entire request including metadata.

## What to try

- **Hugging Face** · Inspect field types for `sft_line_number`. Selecting Null shows 8 of the 22 records. The other 14 contain numbers. Switch the text measurement from `problem` to `formal_statement`. Open a record and expand `messages` to inspect the array.
- **Kaggle** · Inspect `metadata` to see the nested objects. Select a length range and sort by Characters. Open a record to see the original file line, its text and the matching metadata. This conversion uses `text` for the main field.
- Open **Transfer details** to compare the sample size with the file size. Filtering and sorting use the current preview without reading more data.

The reader accepts up to 100 complete lines in the first 256 KiB with up to 128 distinct top-level fields. A line needs a line break to count, even if the last bytes look like a complete object. A cut inside a UTF-8 character cannot add a row. A malformed complete line, duplicate key or unsupported record stops the preview with its line number. If no complete record fits, the reader stops without requesting more bytes.

Empty text, missing fields, `null`, `false` and zero stay distinct. Text lengths count characters in strings only. Arrays and objects are shown as compact JSON. Source formatting can change in this display. The original line number stays attached when sorting or filtering.

## Editions and rights

- **Hugging Face** · NVIDIA, [Nemotron-Math-Proofs-v1 dataset card](https://huggingface.co/datasets/nvidia/Nemotron-Math-Proofs-v1/blob/3b328da00f8d4884d350fb13ef55750426e990d1/README.md), revision `3b328da00f8d4884d350fb13ef55750426e990d1`, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Records can carry separate license and attribution fields. Keep their original author, source and license information with the record. Treat public names and profile links as attribution only.
- **Kaggle** · LEGEND, [UDM L3 MSS version 1](https://www.kaggle.com/datasets/archlegend/udm-l3-mss/versions/1), [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0). The publisher converted and filtered the L3 Multi-Style Synthetic portion of [OpenBMB UltraData-Math](https://huggingface.co/datasets/openbmb/UltraData-Math).

This review covers temporary local inspection. Keep rows and signed storage links out of reports, logs and saved examples. Recheck [rights and privacy](../../data/rights_and_privacy.md) before hosting, exporting, redistributing or accepting another edition.

## Repeat the checks

After [local setup](../../../README.md), run these from the repository root. The first command reports counts, sizes and times. The second compares the samples in memory across the dataset page and its exact edition links.

```powershell
.\.venv\Scripts\python.exe -m mosaic.live.check --jsonl
.\.venv\Scripts\python.exe -m mosaic.live.check --jsonl --editions
```

Hugging Face tree and commit links and the Kaggle version link reproduced the selected file and all returned records. In Chrome, pasted dataset pages and prefixed edition links opened both samples. Filters, sort order, details and transfer counts agreed with the returned records on desktop and phone widths. The browser made one preview request per opening and no direct requests to external sites.

The offline checks use invented records to cover partial lines, duplicate keys, invalid text, distinct field types and unsafe or incorrect responses. Compressed JSONL, arbitrary file links, whole-file validation and larger samples remain outside this check. See the [remaining provider work](../../agent/next_work.md).
