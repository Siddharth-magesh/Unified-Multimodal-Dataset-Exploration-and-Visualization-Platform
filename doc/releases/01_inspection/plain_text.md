# Release 01 · Plain text and public file lists

On 2026-12-31 UTC, Codex checked two public text files and four public dataset pages outside the [record catalogue](../../../mosaic/live/catalog.py). The local checks used Windows, Python 3.12 and Chrome without provider accounts. See the [setup guide](../../../README.md).

## Plain-text preview

Open [TinyStories V2](http://127.0.0.1:8101/huggingface.co/datasets/roneneldan/TinyStories) or [Simple English Wikipedia](http://127.0.0.1:8101/www.kaggle.com/datasets/ffatty/plain-text-wikipedia-simpleenglish). In **Read**, select a line number for its full text and character count. Select **Blank** to find empty or whitespace-only lines. Switch to **Table** to sort by length. Filtering and sorting keep original line numbers and need no further file requests.

| Provider | File | File bytes | Content read | Metadata read | Total bytes read | Complete lines | Blank lines | Time |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Hugging Face | `TinyStoriesV2-GPT4-train.txt` | 2,227,753,162 | 65,536 | 4,286 | 69,822 | 100 | 8 | 1,875 ms |
| Kaggle | `simplewiki_01_of_08.txt` | 73,163,272 | 65,536 | 17,544 | 83,080 | 40 | 13 | 1,547 ms |

These are response body sizes for one preview each, including provider metadata. Headers and repeat checks are separate. Each provider confirmed bytes 0 through 65,535 with HTTP 206, the response for partial content. The reader checks the selected edition, license, destination, size and range. It stops if the provider sends a full response. **Transfer details** shows the actual counts.

### How to interpret a line

- The reader uses the first 64 KiB of a reviewed, uncompressed UTF-8 file larger than that range. It displays up to 100 lines ending in LF or CRLF, the common line endings on Linux and Windows. An optional UTF-8 signature at the start and line endings are excluded from counts.
- A line is a position in the file. Wrapping on screen does not create a new record. The reader preserves paragraph breaks as blank lines and makes no assumption that one line is a whole story or article. The total line count and representativeness of this prefix remain unknown.
- Each Unicode code point counts once, including each space or tab. A blank line can have length zero or contain whitespace. Open its number to see the difference. **Show spaces and tabs** gives a separate marked view.
- A cut through a line or a character at the end produces no extra line. If none fits, the reader stops. Malformed UTF-8, unsupported controls or a stray carriage return in a complete line stop the preview with a line number. No text is included in error reports.
- The [preview limits](build_plan.md) still cover the full request. Results and filters last only for the current exploration.

### Sources and rights

- **TinyStories V2** by Ronen Eldan and Yuanzhi Li. [Hugging Face dataset card](https://huggingface.co/datasets/roneneldan/TinyStories/blob/f54c09fd23315a6f9c86f9dc80f725de7d8f9c64/README.md), revision `f54c09fd23315a6f9c86f9dc80f725de7d8f9c64`. The selected training file contains synthetic stories. The excerpts remain under the [Community Data License Agreement, Sharing 1.0](https://spdx.org/licenses/CDLA-Sharing-1.0.html). Preserve credit and license access.
- **Simple English Wikipedia** by [Wikimedia contributors](https://simple.wikipedia.org/), converted to plain text by Ffatty. [Kaggle version 5](https://www.kaggle.com/datasets/ffatty/plain-text-wikipedia-simpleenglish/versions/5), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Only the first of eight text files is enabled. Keep attribution and share-alike terms with the excerpts.

These checks cover temporary local display of complete lines and sample counts. MOSAIC numbers and filters the excerpt and leaves the source unchanged. Avoid saving excerpts, personal details in text or temporary links. Review [rights and privacy](../../data/rights_and_privacy.md) again before hosting or exporting content or changing editions.

## Public links outside the catalogue

These observations describe the initial file overview. The later [automatic preview check](automatic_previews.md) enabled samples for eligible files, including Iris.

A [supported dataset address](../../product/journeys/dataset_links.md) can open a **File overview**. MOSAIC extracts the owner and dataset name, requests the provider's public metadata, and checks the identity, public access and current version. It shows file names and sizes, the reported license when present, and the version. Names appear as text. They cannot start a download.

Each provider metadata response is limited to 512 KiB. The overview shows up to 100 entries from the returned list and marks partial results, including a Kaggle page with more entries. Search and extension filters apply to this list only. Oversized metadata, an access restriction or an edition mismatch can stop the overview. Access to a listing alone never enables record previews.

| Public page tested | Edition at the check | Files shown | Metadata bytes | File content bytes |
| --- | --- | --- | --- | --- |
| [IMDb on Hugging Face](http://127.0.0.1:8101/huggingface.co/datasets/stanfordnlp/imdb) | `e6281661ce1c48d982bc483cf8a173c1bbeb5d31` | 5 | 4,271 | 0 |
| [SQuAD on Hugging Face](http://127.0.0.1:8101/huggingface.co/datasets/rajpurkar/squad) | `7b6d24c440a36b6815f21b70d25016731768db1f` | 4 | 3,520 | 0 |
| [Iris on Kaggle](http://127.0.0.1:8101/www.kaggle.com/datasets/uciml/iris) | 2 | 2 | 5,356 | 0 |
| [Red wine quality on Kaggle](http://127.0.0.1:8101/www.kaggle.com/datasets/uciml/red-wine-quality-cortez-et-al-2009) | 2 | 1 | 13,991 | 0 |

These measurements established anonymous access to public listing information. They do not establish rights to redistribute the data or perform bulk analysis.

## Repeat the checks

```powershell
.\.venv\Scripts\python.exe -m mosaic.live.check --plain-text
.\.venv\Scripts\python.exe -m mosaic.live.check --plain-text --editions
```

The second command compared the complete in-memory previews across dataset pages and exact version links. The Hugging Face tree and commit links and the Kaggle version matched. The commands print counts, sizes and times without printing text.

Use IMDb above to verify that **Transfer details** shows zero sample bytes when the license is unclear. Iris now opens a sample. The live browser check covered pasting and prefixing links, opening the longest displayed lines, filtering, sorting and checking file names at widths from 320 to 1360 pixels. Each opening made a single preview request to MOSAIC. Offline tests use invented inputs for invalid encodings, interrupted lines, whitespace, restricted listings, incomplete lists and changed versions.
