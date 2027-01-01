# Release 01 · Browse files inside a ZIP

On 2026-12-31 UTC, Codex used the local Windows build, Python 3.12 and Chrome to open public archives on Hugging Face and Kaggle. Both previews listed the archive contents before reading a record. Each selection returned a partial sample from one file. No archive or extracted file was saved.

## Try it locally

Start the [local explorer](../../../README.md). Paste the public dataset page or use either link below.

1. On [Hugging Face Census](http://127.0.0.1:8101/huggingface.co/datasets/DataDock/census.gov-acs), search the outer file list for `acsdt1y2018.zip`. Choose **Preview**. Inside the ZIP, search for `b00001.dat`. Select **Preview** on that row to see the table and charts.
2. On [Kaggle US flights](http://127.0.0.1:8101/www.kaggle.com/datasets/samuelpombourcq/us-flight-delays-and-cancellations-2025-2026), choose **Browse dataset ZIP**. Pick `daily_airport_stats.csv`. Use **Browse ZIP contents** to switch to `airlines.csv`. Use **Browse files** for the provider’s original files, including direct Parquet selection.

Search, pages and the file-type filter run locally on the directory. **Size in bytes** gives the original size and the smaller line gives the bytes stored inside the ZIP. Choose **Previewable only** to hide files that cannot be selected. A preview can still fail if the record format or local file header differs from the directory. When the directory is still verified, the reader keeps the choices and reports any bytes spent checking the file. An edition or directory change requires reopening the archive.

## Live measurements

Each row below is a separate request after the dataset file list. That initial list used 10,593 bytes on Hugging Face and 17,676 bytes on Kaggle. Each **Total** includes the provider metadata fetched again. **ZIP index** includes the directory, end record and any local headers. The **Sample** column counts compressed bytes. Expanded bytes describe work in memory and are excluded from the network total.

| Edition and action | Files in ZIP | Rows | ZIP index | Sample | Expanded | Total | Time |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [DataDock Census · acc51681](https://huggingface.co/datasets/DataDock/census.gov-acs/tree/acc516811801420d61358e29a5e774ea8f7192f6) · directory | 1,368 | 0 | 126,520 | 0 | 0 | 137,113 | 1.484 s |
| `acsdt1y2018-b00001.dat` | 1,368 | 100 | 126,600 | 17,583 | 65,536 | 154,776 | 2.047 s |
| `acsdt1y2018-b01001a.dat` | 1,368 | 100 | 126,601 | 65,536 | 65,536 | 202,730 | 1.937 s |
| [samuelpombourcq US flights · version 1](https://www.kaggle.com/datasets/samuelpombourcq/us-flight-delays-and-cancellations-2025-2026/versions/1) · directory | 5 | 0 | 462 | 0 | 0 | 18,138 | 1.641 s |
| `daily_airport_stats.csv` | 5 | 100 | 535 | 65,536 | 65,536 | 83,747 | 2.265 s |
| `airlines.csv` | 5 | 3 | 494 | 210 | 332 | 18,380 | 2.594 s |

The Hugging Face ZIP contains 539,187,304 bytes. The Kaggle ZIP contains 334,512,573 bytes. The first three requests on each site, from dataset page through the first table, used 302,482 and 119,561 bytes respectively. The small airlines sample ended after three complete records because the reader stops at half the compressed file or earlier. Counts describe the sample only.

Both dataset pages reported [CC0](https://creativecommons.org/publicdomain/zero/1.0/). The [access and privacy checks](automatic_previews.md) apply to each request. The tables support temporary local display and calculations. This review does not establish underlying ownership, rights to every file or clearance for a hosted trial. No credentials, permanent copies or model calls were used.

## What the reader verifies

- For a listed ZIP, check the selected file and edition and request the 22-byte end record. For a Kaggle dataset ZIP, first read a 30-byte header to confirm the archive size. The public dataset ID and pinned version must lead to the expected storage path. A ZIP offered for a single Kaggle file must still contain only that named file.
- Offer **Browse dataset ZIP** on eligible Kaggle listings with a complete public list and at least two supported text data files. Match every regular file name and original size to that list. Preserve restrictions on individual files. A missing or additional file stops the preview. This action is separate from selecting a file on Kaggle.
- The ZIP directory lists paths, sizes and starting positions. Allow at most 2,048 entries including folders and at most 256 KiB of directory data. Show file paths up to 160 bytes, 12 files per page. Skip folder entries. Refuse duplicate paths including case variants, unsafe paths, links, overlapping positions, encrypted or streamed entries, comments and split volumes. Support ZIP64 file sizes with a standard ZIP end record.
- On selection, recheck access, the edition, archive size and the directory fingerprint. Verify the chosen local header, name, flags, checksum field and sizes against the directory and the next file boundary. Check the destination and entity tag across byte ranges. A partial sample cannot verify the whole file’s checksum.
- Preview stored or Deflate-compressed CSV, TSV, JSONL, NDJSON and plain text. The multi-file reader also checks `.dat` files for a UTF-8 table with a header and vertical bars between fields. Other DAT layouts are unsupported. Nested archives, images and Parquet inside a ZIP have no preview here. [Direct images](image_previews.md) and [direct Parquet files](parquet.md) retain their own readers.
- Read at most half the selected compressed payload and at most 64 KiB. Stop expansion at half the stated original size or the format limit, whichever comes first. The limit is 256 KiB for JSON Lines and 64 KiB for other supported text. Keep at most 100 complete records. The same 10 MiB, 10 second and 512 MiB worker limits apply. [Single-file ZIP and GZIP](compressed_previews.md) remain available.

## Repeat the checks

```powershell
.\.venv\Scripts\python.exe manage.py test mosaic
npm.cmd --prefix web run build
npm.cmd --prefix web test
.\.venv\Scripts\python.exe -m mosaic.live.check --archives
```

Only the final command needs public provider access. It verifies the directories and both selections per archive and reports counts and byte totals. Chrome checks covered both providers at widths of 1,360, 375 and 320 pixels. The local tests use invented files to exercise directory changes, unsafe paths, file restrictions, overlapping offsets, nested archives, mismatched responses and refusal without exposing records.
