# Release 01 · ZIP and GZIP previews

On 2026-12-31 UTC, Codex verified bounded previews on a local Windows build using Python 3.12 and Chrome. The four samples below each returned 100 complete records. Each used a public link, no sign-in and no full file download.

This review covers single-file previews. The later [multi-file archive review](archive_exploration.md) describes how to search a ZIP and select one file.

## Try a preview

Start the [local explorer](../../../README.md). Open [Shakespeare plays on Kaggle](http://127.0.0.1:8101/www.kaggle.com/datasets/guslovesmath/shakespeare-plays-dataset) or [arXiv abstracts on Hugging Face](http://127.0.0.1:8101/huggingface.co/datasets/gfissore/arxiv-abstracts-2021). Check the selected file, filter the sample using a chart and inspect a record. Open **Transfer details** to compare the archive size with the amount read.

For a dataset with several files, try [English words](http://127.0.0.1:8101/www.kaggle.com/datasets/bwandowando/479k-english-words) and choose `words.txt`. Kaggle lists a text file and sends it inside a ZIP. The reader verifies both names and the uncompressed size. On [US statutes](http://127.0.0.1:8101/huggingface.co/datasets/docketx/us-statutes), select `data/ak/statutes.jsonl.gz`.

## What the counts mean

The preview request total includes provider metadata, any ZIP headers and directory, and the archive sample. The expansion column reports bytes produced in memory for parsing. The network count excludes these bytes. When the page first asks the user to choose, the listing is a separate request.

| Publisher and exact edition | Archive size in bytes | ZIP headers and directory | Archive sample | Expanded bytes | Total bytes read | Preview time |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Kaggle · guslovesmath/shakespeare-plays-dataset v1](https://www.kaggle.com/datasets/guslovesmath/shakespeare-plays-dataset/versions/1) | 2,745,232 | 180 | 65,536 | 65,536 | 76,443 | 2.13 s |
| [Kaggle · bwandowando/479k-english-words v5](https://www.kaggle.com/datasets/bwandowando/479k-english-words/versions/5) | 1,487,379 | 156 | 65,536 | 65,536 | 74,834 | 2.19 s |
| [Hugging Face · gfissore/arxiv-abstracts-2021](https://huggingface.co/datasets/gfissore/arxiv-abstracts-2021/tree/e4c5fbd4dec8e46a5dc869216fe1c94cc585757a) | 939,914,256 | — | 65,536 | 185,742 | 67,994 | 1.25 s |
| [Hugging Face · docketx/us-statutes](https://huggingface.co/datasets/docketx/us-statutes/tree/c5d335e0029a65b400fbe37392e9c31e3590dca6) | 6,774,940 | — | 65,536 | 262,144 | 74,335 | 1.27 s |

The initial lists used 9,142 bytes for English words and 8,799 bytes for US statutes. The selected CSV was `shakespeare_plays.csv`, originally 10,084,930 bytes. Its first header is blank. The preview keeps the values under **Unnamed column 1** and refuses a conflicting heading. The arXiv file was `arxiv-abstracts.jsonl.gz`.

All four dataset listings reported [CC0](https://creativecommons.org/publicdomain/zero/1.0/). These checks cover temporary display and sample charts under the [automatic preview rules](automatic_previews.md). They do not settle ownership, permissions for every underlying work, bulk storage or redistribution. Check terms and access again for each request. The separate [source review](source_review.md) still applies before an online trial.

## How reads stay bounded

- Keep the current provider, public edition, access and file checks. Verify the storage path and every partial byte response. Reject changes of size, destination path or entity tag between ranges. No archive or extracted file is written to disk.
- **ZIP** accepts one regular CSV, TSV, TXT, JSONL or NDJSON member stored directly or compressed with Deflate. Read the local header, the end record and the directory separately. Check the name, sizes, flags, compression, file location and matching checksum fields. A single directory entry and local header are each limited to 4 KiB. Accept ZIP64 member sizes with a standard directory end record, as used by Kaggle.
- **GZIP** requires a recognizable data suffix before `.gz` or `.gzip`. Check the header and any stored file name, then expand from the start of the first stream. Reject a stream ending inside the requested prefix. The reader cannot detect later streams or corruption beyond the sample.
- Read at most 64 KiB of the GZIP file or ZIP member payload, and at most half of that file or payload. For new links, stop expansion at 64 KiB for tables and plain text or 256 KiB for JSON Lines. The previously reviewed Kaggle CSV readers retain their 1 MiB expansion ceiling. Keep at most 100 complete records. The 10 MiB transfer, 10 second deadline and 512 MiB process limits still apply.
- The archive reader cannot validate a whole-file checksum from a partial read. The single-file Kaggle wrapper must contain exactly one member. All readers decline comments, split volumes, encryption, streaming ZIP data descriptors, unsafe paths, nested archives and unsupported data types. A GZIP file without a known data suffix and a compressed Parquet file are outside this check. The existing [Parquet reader](parquet.md) needs direct access to the file.

A [Hugging Face Census ZIP](https://huggingface.co/datasets/DataDock/census.gov-acs/tree/acc516811801420d61358e29a5e774ea8f7192f6) failed the single-file end-record check. The 539,187,304-byte archive `acsdt1y2018.zip` required just 30 header bytes and 22 end bytes to reach that decision. The original reader returned the file overview with no records and counted 10,645 bytes including provider metadata. The [directory reader](archive_exploration.md) now lists the 1,368 files and previews selected tables.

## Repeat the checks

```powershell
.\.venv\Scripts\python.exe manage.py test mosaic
npm.cmd --prefix web test
.\.venv\Scripts\python.exe -m mosaic.live.check --compressed
```

The last command checks the four public editions and prints byte counts and timings without printing records. The existing catalogue and automatic live checks also passed. The offline checks cover a directly listed ZIP, a Kaggle ZIP, GZIP, stored TSV, changing objects, unsafe names, mismatched members, excessive expansion, sensitive values and incomplete records. Browser checks covered the transfer breakdown, row details and screens down to 320 pixels. A directly listed single-file ZIP used invented records. The successful live ZIPs came from Kaggle and the live GZIPs came from Hugging Face. Recheck other provider and format combinations before claiming equivalent live coverage.
