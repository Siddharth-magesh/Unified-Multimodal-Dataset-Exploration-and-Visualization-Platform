# B02 · Live preview evidence

On 2026-12-31 the local Django reader opened five public datasets without account credentials. A sixth link returned repository information only. The browser contacted the local application exclusively. No dataset, archive, row file or thumbnail was saved to disk. The [source review](source_review.md) tracks the remaining launch cases.

## Measured transfers

These are measured provider response bodies in bytes on Windows with Python 3.12, HTTPX 0.29.0, Pillow 13.0.0 and Chrome. **Total** includes an earlier request for the selection list where necessary. **Preview** includes the metadata recheck, sample and any linked images from the selected request. Transfer details in the application show that request alone. Sizes exclude transport headers, TLS and browser assets. Dataset sizes use decimal units.

| Provider and dataset | Size reported | Rows | Initial choices | Preview | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hugging Face · Cosmopedia | 92.20 GB | 41 | 30,531 | 226,229 | 256,760 |
| Kaggle · US flights | 592.43 MB | 100 | 0 | 70,473 | 70,473 |
| Hugging Face · Fashion-MNIST | 36.11 MB | 100 | 3,589 | 77,410 | 80,999 |
| Kaggle · Fashion-MNIST | 210.17 MB | 100 | 16,800 | 82,336 | 99,136 |
| Kaggle · Clothing reviews | 8.48 MB | 100 | 0 | 75,537 | 75,537 |
| Hugging Face · Retail Product Vision | 216.43 GB repository storage | No preview | 4,830 | 0 | 4,830 |

Two Chrome runs covered each dataset once by URL paste and once by local prefix. Each run made nine preview requests, including three selection lists. Sample request times ranged from 1.17 to 1.50 seconds in these runs. This is a small observation, not a service guarantee. Checks covered source identity, selection, byte totals, filtering and opening details without another preview request. Both image previews yielded 12 readable 28 × 28 thumbnails. The source totals can change.

## How to reproduce

Follow [local setup](../../../README.md), choose **Datasets**, then select the file or split listed below. Use **Transfer details** for the exact count. To repeat just the provider checks, run the following from the repository root. This is a real network operation. It prints identifiers and counts only and exits unsuccessfully if the expected partial reads cannot be verified.

```powershell
.\.venv\Scripts\python.exe -m mosaic.live.check
```

The command requests the known selections directly, so its total corresponds to the **Preview** column for the five readable datasets. An ordinary test run stays offline.

## Access and rights review

Codex reviewed the publisher cards and access behavior for this local evaluation. Use only the listed sources, versions and purposes. Keep the publisher, original link, license and sample qualification visible. Review terms again before a hosted trial. No permission for redistribution, training, retention or third-party inference is inferred from this evaluation.

| Source and terms | Edition and observation |
| --- | --- |
| [HuggingFaceTB / Cosmopedia](https://huggingface.co/datasets/HuggingFaceTB/cosmopedia) · [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0) | `0ae6ec63f91742bd2d1eaef4f02232c55d719385` · `auto_math_text/train` has 1,949,895 rows. The viewer sent 195,698 bytes for 41 rows and marked the response limited. No individually shortened cells were reported in that sample. Show generated text and selected descriptors only. |
| [US Department of Transportation / Flight Delays](https://www.kaggle.com/datasets/usdot/flight-delays) · [CC0](https://creativecommons.org/publicdomain/zero/1.0/) | Version 1 · `flights.csv` is 592,406,591 bytes. Storage returned 65,536 bytes from a 200,056,978 byte ZIP. Keep the 100 complete flight records separate from any whole-year statistics. |
| [Zalando / Fashion-MNIST](https://huggingface.co/datasets/zalando-datasets/fashion_mnist) · [MIT, © 2017 Zalando SE](https://github.com/zalandoresearch/fashion-mnist/blob/master/LICENSE) | `531be5e2ccc9dba0c201ad3ae567a4f3d16ecdd2` · `fashion_mnist/train` has 60,000 rows. The viewer and thumbnails used 73,821 bytes. Each image address must match the selected revision, split and row. |
| [Zalando Research / Fashion-MNIST](https://www.kaggle.com/datasets/zalando-research/fashionmnist) · the publisher includes the [MIT notice](https://github.com/zalandoresearch/fashion-mnist/blob/master/LICENSE) in its description | Version 4 · `fashion-mnist_train.csv` is 133,047,193 bytes. Used 65,536 bytes from a 35,194,054 byte ZIP. Reconstructed each picture from 784 intensities in its own row. Class names are derived from the label numbers. |
| [nicapotato / Clothing reviews](https://www.kaggle.com/datasets/nicapotato/womens-ecommerce-clothing-reviews) · CC0 | Version 1 · `Womens Clothing E-Commerce Reviews.csv`. Used 65,536 bytes from a 2,924,120 byte ZIP. The publisher describes the text as anonymized. Treat free text as potentially sensitive and do not log or retain it. |
| [habibCSEBRUR / Retail Product Vision](https://huggingface.co/datasets/habibCSEBRUR/retail-product-vision-200gb) · [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) | `305b05a56d87dadfc9741d9bb8ece50840e53508` · The publisher limits use to noncommercial research and warns that the images belong to third parties. The size endpoint had no indexed splits at review time. Keep this metadata-only. The reported storage is not a count of examples or confirmed downloadable file size. |

## What prevents a full download

- **Hugging Face.** Check public access, license and exact revision. Use the [size endpoint](https://huggingface.co/docs/dataset-viewer/size) and [first rows](https://huggingface.co/docs/dataset-viewer/first_rows). Never fall back to original shards. Exclude shortened values from length filters. Re-encode at most 12 verified Fashion-MNIST images in memory.
- **Kaggle.** Resolve the current reviewed version and selected file. Ask for bytes 0 through 65,535. Require HTTP 206, matching range and length, and an archive larger than the range. Reject a full response before consuming the file body. Read one named deflated CSV member with at most 1 MiB of expanded output. Discard an unfinished row. No archive extraction or full-file checksum validation takes place.
- **Both.** Enforce the 100-row, 12-thumbnail, 10 MiB and 10-second budgets with stricter per-response limits. Run one disposable reader per local server process with a 512 MiB process memory ceiling. No credentials, provider sessions, automatic fallback download or external browser image requests. Cancellation signals the reader and a hard deadline covers stalled requests.
- **When access changes.** The [catalog](../../../mosaic/live/catalog.py) binds exact canonical addresses and reviewed editions. Any unexpected revision, terms, access response or destination stops the read. Remove an affected catalog entry and restart the local service to withdraw it. Do not silently substitute another release or an invented example.

## Boundaries

B02 recognized the six listed addresses. Later work added [more sources](connected_views.md) and [reviewed edition links](source_review.md). Arbitrary files remain unsupported. Only the named selections above were exercised end to end. Partial archives cannot prove integrity of the whole file. A first sample cannot establish representativeness. Broader file support, independent text captions paired with images, support across user populations and production hosting remain open. See the [build plan](build_plan.md).
