# Release 01 · Hugging Face and Kaggle

The owner chose both providers for dataset links in [D10](../../coordination/decisions.md). This review covers opening a known dataset. Searching either provider is a separate [Release 02](../02_discovery/README.md) question.

## What the provider guides say

Official guides reviewed 2026-12-31 UTC. The subsequent [B02 live checks](live_results.md) used public access without credentials. See that report for the exact editions, licenses, timings, byte counts and limitations. Quotas and hosted operating costs remain unverified.

| Provider evidence | Consequence for a person opening a link |
| --- | --- |
| Hugging Face documents a [preview of up to 100 rows](https://huggingface.co/docs/dataset-viewer/first_rows) for a specified dataset, configuration and split. Its 1 MB response limit can shorten the result or individual values. | Show how many rows arrived. Mark shortened fields and exclude them from measurements that require complete values, such as document length. Explain any exclusion. |
| Hugging Face documents [selected rows and media](https://huggingface.co/docs/dataset-viewer/rows). Cached images can become unavailable. | A missing preview does not establish that the source record has no image. Keep the record and its caption together. Recheck the edition before refreshing. |
| Hugging Face [gated datasets](https://huggingface.co/docs/hub/datasets-gated) can require an access request on the provider's site. | Seeing the dataset page cannot establish that a reader may open the files. Leave consent and approval with the provider. |
| [KaggleHub](https://github.com/Kaggle/kagglehub#authenticate) describes sign-in for private resources and public resources requiring consent. Its [dataset examples](https://github.com/Kaggle/kagglehub) show selecting a version or individual file. | A public listing may still require permission. Identify the version and selected file before describing what was inspected. |
| Kaggle's [dataset command guide](https://github.com/Kaggle/kaggle-cli/blob/main/docs/datasets.md) describes listing files and downloading a selected file, which may arrive compressed. | Selecting one file does not guarantee a small read. Check transfer and expanded size limits before processing. Verify whether a small preview is possible for each format. |

These guides describe provider capabilities. They do not determine the project's technology choices or grant permission to display third-party data. Apply the [rights review](../../data/rights_and_privacy.md) to each intended use.

## Agreed access for Release 01

Under [D11](../../coordination/decisions.md), check access separately for the listing, selected files and linked images. Use only public access. Never ask for credentials, use a shared provider account, forward a browser session or accept terms on someone’s behalf. A reader’s account on the source site does not change what MOSAIC can show.

| What the provider allows | What the reader sees |
| --- | --- |
| Public files with permission to display examples | A preview within the agreed limits, with its selection and actual coverage. |
| Public description but files require sign-in, consent or approval | Permitted public details and a link to the provider’s access instructions. No preview, computed counts or charts from restricted files. |
| A public table links to images that require sign-in | Permitted rows remain visible. Keep the image position in each affected row and explain the restriction. Count inaccessible images separately from absent images. |
| No public listing or no clear reason for a failed read | Explain that the information is unavailable. Avoid guessing whether the dataset is private, missing or temporarily offline. |
| A previously public file becomes restricted | Stop displaying the file, saved previews and affected summaries. Apply the [removal rules](../../data/storage/retention.md). |

The rule applies to access at Hugging Face and Kaggle. The planned MOSAIC trial is by invitation. It cannot change provider permissions.

## Required coverage at launch

[Decision D12](../../coordination/decisions.md) requires the same interactive capabilities on both providers for eligible public datasets. Verify each cell with a permitted real example while signed out. A description alone cannot establish interactive support.

| Exploration task | Hugging Face | Kaggle |
| --- | --- | --- |
| Filter a table and inspect matching rows | [Palmer Penguins](connected_views.md) · 100 of 344 rows, numeric and missing filters verified. | [US flights](live_results.md) · 100 rows, filter and details verified. |
| Explore text lengths and read matching documents | [Cosmopedia](live_results.md) · 41 rows, length filtering and details verified. | [Clothing reviews](live_results.md) · 100 rows, length filtering and details verified. |
| Inspect an image collection and its available details | [Fashion-MNIST](live_results.md) · 12 thumbnails, 28 × 28, verified. | [Fashion-MNIST](live_results.md) · 12 thumbnails, 28 × 28, verified. |
| Follow links between fields, text and images in one record | [Synthetic Shapes](connected_views.md) · 10 descriptions and viewer images linked by revision and row. | [Prompt2Image](connected_views.md) · five generation prompts linked to PNG files by image ID. |

B03 demonstrated all eight operations on the listed editions. The paired samples use generated descriptions or prompts. Human caption accuracy remains unverified. All eight cases must pass before release. Each cell should link to its reviewed example, edition, observations and limits once available. Use the same criteria on both providers. An unsupported file format or a restricted dataset can still be out of scope, but a missing capability on one provider cannot be covered by the other.

## Edition links verified on 2026-12-31

Codex compared the public Fashion-MNIST pages with explicit edition links on Windows using the [same access rules and licenses](live_results.md). The [link guide](../../product/journeys/dataset_links.md) explains the accepted formats. Only the current reviewed revision or version can be opened. Historical browsing remains unsupported.

| Publisher and selection | Edition page tested | Dataset page bytes | Edition link bytes | Rows and thumbnails |
| --- | --- | ---: | ---: | --- |
| Hugging Face · zalando-datasets · `fashion_mnist/train` | [Tree](https://huggingface.co/datasets/zalando-datasets/fashion_mnist/tree/531be5e2ccc9dba0c201ad3ae567a4f3d16ecdd2) | 77,410 | 77,410 | 100 rows and 12 pictures matched |
| Hugging Face · zalando-datasets · `fashion_mnist/train` | [Commit](https://huggingface.co/datasets/zalando-datasets/fashion_mnist/commit/531be5e2ccc9dba0c201ad3ae567a4f3d16ecdd2) | 77,410 | 77,410 | 100 rows and 12 pictures matched |
| Kaggle · zalando-research · `fashion-mnist_train.csv` | [Version 4](https://www.kaggle.com/datasets/zalando-research/fashionmnist/versions/4) | 82,336 | 82,336 | 100 rows and 12 pictures matched |

Run `.\.venv\Scripts\python.exe -m mosaic.live.check --editions` to compare the available parts, publisher total, license and all returned rows including image bytes in memory. It prints counts and identifiers only. The table covers individual training requests. The separate selection list required 3,589 bytes on Hugging Face and 16,800 on Kaggle. Switching to `fashion_mnist/test` and `fashion-mnist_test.csv` kept the chosen edition and returned 100 rows each. The same 10 MiB and 10 second limits apply to each request.

Chrome opened page and edition links by paste and prefix, with selection changes at a 375 pixel width. Simulated clipboard success and denial both produced the exact provider address. A deliberately unknown Hugging Face revision and Kaggle version 3 stopped locally without loading another edition. Offline checks verified that unsupported links never start a reader and a mismatched response cannot populate the page.

The 14 edition page addresses for the nine sources in the original review returned HTTP 200 during header checks. The original comparison covered the two Fashion-MNIST datasets. The [current list](../../../mosaic/live/catalog.py) also includes the JSONL editions below. A page response alone cannot verify access to files or permission to display them. Review changes to the edition, publisher terms or link format before accepting them.

## JSON Lines verified on 2026-12-31

The [JSON Lines review](jsonl.md) records exact editions, rights, byte counts and the comparison of direct dataset pages with version links. Both providers returned the first 256 KiB of a large uncompressed file. The preview keeps complete records and their field types. Files with compression and unreviewed links remain outside this check.

## Parquet verified on 2026-12-31

Both providers served precise byte ranges for the two [flight and weather files](parquet.md). The same selections returned identical projected records and field types. This comparison covers specific mirrored files. Separate publishers and other Parquet layouts need review.

## Plain text and file listings verified on 2026-12-31

The [text and listing review](plain_text.md) covers the first 64 KiB of two large text files and public metadata from four other dataset links. On each provider, record previews still require separate permission and file checks. A file listing cannot establish that its contents can be displayed.

## Automatic previews verified on 2026-12-31

The [automatic preview measurements](automatic_previews.md) cover sources outside the catalogue, verified editions, file selection and the conditions for showing sample records. Both providers returned identical Iris samples. Image references outside the catalogue and other licenses still require separate checks.

## ZIP and GZIP verified on 2026-12-31

The [compressed file review](compressed_previews.md) records exact versions, rights, downloaded bytes and the separate expansion limits. Both Kaggle ZIP examples and both Hugging Face GZIP examples yielded partial samples. Archive layouts outside the verified subset remain unsupported.

## Automatic image previews verified on 2026-12-31

The [image review](image_previews.md) covers standalone galleries and explicit links to CSV records on both providers. It records the editions, terms, byte counts, outcomes for missing pictures and limits of this check. Only eligible images listed in the same edition can be fetched. Images inside multi-file archives and embedded image data remain unsupported.

## Multi-file ZIP exploration verified on 2026-12-31

The [archive review](archive_exploration.md) records two selections each from a listed Hugging Face ZIP and a Kaggle dataset ZIP. Each selection rechecked the edition and directory. Kaggle’s ZIP also matched the complete provider file list. Files in other archive formats and compressed Parquet files still need separate review.

## Evidence still needed for P03

1. Extend the edition comparison to each new reader. Keep direct file, notebook and competition links outside any support claim until reviewed.
2. Keep [B02 limits](live_results.md) in effect for time, bytes transferred, expanded data, image dimensions, memory and retention. Use permitted material only. Record the limits with each observation.
3. For **each provider**, assess a table, text collection, image collection and linked example against the [coverage cases](../../data/sources/candidates.md). Record verified, limited, unsupported or unverified for each operation using the [source review method](../../data/sources/onboarding.md).
4. Show which examples could actually be previewed, how much was read and whether the original selection can be reproduced. Record linked records at one edition. Never infer that a file named after a caption is its matching image.
5. Review a restricted example through public documentation or an invented response. Check the [provider acceptance cases](acceptance.md) and record remaining gaps. Resolve gaps in the required cases before launch. Publish the supported link and file formats for each provider.
