# Release 01 · Automatic image and multimodal previews

On 2026-12-31 UTC, Codex checked public datasets outside the catalogue on Windows with Python 3.12 and Chrome. The local explorer can show a collection of pictures and connect records to pictures from the same edition. It uses no provider credentials.

## Try the two views

1. Start [MOSAIC locally](../../../README.md). Open [JPEG variants on Hugging Face](http://127.0.0.1:8101/huggingface.co/datasets/Toolster/jpeg-variants-test-images). The single eligible table opens automatically. Select an image to see its original dimensions, verified path and the fields for that row.
2. Open [Paired Lighting Shapes on Kaggle](http://127.0.0.1:8101/www.kaggle.com/datasets/meahadihasan/paired-lighting-shapes). Choose **Preview** beside `manifest.csv`. Filter by shape. Switch between **Images** and **Records**. The `image` column supplies the picture. The `mask` column stays visible as a separate value.
3. For a gallery without a table, open [Synthetic assets on Hugging Face](http://127.0.0.1:8101/huggingface.co/datasets/hf-internal-testing/transformers-synthetic-assets) or choose **Preview images** on [Geometric Shapes on Kaggle](http://127.0.0.1:8101/www.kaggle.com/datasets/reevald/geometric-shapes-mathematics). **Browse files** returns to the list. Gallery charts count file formats and listed file sizes in bytes. They include eligible files whose pixels were never read.
4. Choose **Image availability** in the category menu. **Available** means the reader produced a thumbnail. **No reference** means the row lacks an image value. **Unavailable** includes unresolved paths and rejected files. **Not loaded** means a preview limit applied. Filtering and sorting keep the original row numbers and never request replacement pictures.
5. Open **Transfer details** to see metadata, record bytes, image bytes and the total for the latest request. The initial file list is a separate request on a partial listing.

## What connects a picture to a record

- Apply the [automatic access and privacy rules](automatic_previews.md) before opening files. Check both the dataset and each file. Only public CC0 1.0 or CC BY 4.0 listings with no detected restrictions can enter this path. The [reviewed catalogue](source_review.md) keeps its existing rules, including the metadata-only retail collection.
- A complete list opens its one eligible record file first. Without a record file, eligible images form one gallery. Multiple record files or a partial list require a choice. The file browser shows at most 100 files. For large mixed listings, eligible data files come first so a table can be found behind hundreds of images.
- On Kaggle, the reader can inspect up to five pages of 200 entries when the listing includes images. Those pages share a 512 KiB allowance. The dataset description has its own 512 KiB allowance. On Hugging Face, one 512 KiB response supplies the description and file information. All responses count toward the same request limit. A path may match a verified entry beyond the 100 shown.
- Check complete records in CSV, TSV, JSONL, NDJSON or selected flat Parquet columns, including [supported compressed text](compressed_previews.md). Look for a single explicit image field such as `file_name`, `image`, `image_path` or `filepaths` with a supported extension. Show a caption or label from that row when present. If several fields qualify, leave the pictures unpaired. Parquet tries to include a unique image path and caption when eligible images are listed. A manual column selection always takes precedence.
- Match an exact, case-sensitive path from the dataset root or the record file’s folder. A leading `./` explicitly selects the folder. Withhold ambiguous paths, including unqualified paths with two possible locations in partial Kaggle lists. Never search by filename alone, infer from row order, execute dataset code or follow a URL from a cell. Unmatched images keep their place in the record.
- Recheck the selected edition and provider destination. Only the verified dataset file endpoint and one matching storage redirect are allowed. Stop on a changed size, wrong object, unsupported encoding or unexpected range. An unavailable picture leaves the valid record in place. A hard worker timeout can stop the request.

## Limits and interpretation

Each preview is limited to 100 records, the first 12 positions for thumbnails, 10 MiB of incoming response bodies including failed image reads, 10 seconds and a 512 MiB worker. Repeated references reuse one result within the request. The reader reserves time to return the records and may stop earlier. In an image-only collection it leaves at least one image unread. This also means a single-image collection can show file information alone.

MOSAIC reads a whole eligible JPEG, PNG or WebP file to produce its thumbnail. Each file must fit 600 KiB and 1,048,576 pixels. The decoded format must match the extension. The reader rejects animation, applies orientation, fits the picture within 320 × 320 pixels and encodes a fresh PNG without source metadata. Dimensions describe the oriented original. Only thumbnails reach the browser. Record files still require partial reads. No archive is unpacked to find an image. Embedded image data, external URLs and multiple pictures per row remain outside this path.

The interface credits the source, publisher listing, edition and license. It describes the sampling and thumbnail changes. These checks cover temporary local inspection only. Provider labels and screening of metadata, paths and records cannot establish ownership, detect every sensitive picture or verify the consent of people pictured. Review those risks and publisher credits before wider access. No image was sent to a model or saved for reuse.

## Live measurements

The totals include provider metadata and any unsuccessful image bodies read. Record bytes cover the selected CSV prefix. Gallery rows come from the listing. Timings and the number of pictures loaded can change with the connection.

| Source and exact edition | Terms | View | Dataset bytes | Rows | Pictures | Record bytes | Image bytes | Total bytes | Time |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Toolster · JPEG variants](https://huggingface.co/datasets/Toolster/jpeg-variants-test-images/tree/fdb8759cedc17d99da3d25d6944af5ab732fbb53) | CC0 | `metadata.csv` | 26,615,856 | 39 | 12 | 15,747 | 749,838 | 787,073 | 5.141 s |
| [meahadihasan · Paired Lighting Shapes](https://www.kaggle.com/datasets/meahadihasan/paired-lighting-shapes/versions/1) | CC BY 4.0 | `manifest.csv` | 2,291,277 | 100 | 12 | 35,490 | 34,823 | 398,801 | 5.515 s |
| [hf-internal-testing · Synthetic assets](https://huggingface.co/datasets/hf-internal-testing/transformers-synthetic-assets/tree/ebbc5c6ba1e8883ddafd0492ff1762825cb8008f) | CC0 | Gallery | 6,656,670 | 30 | 7 | 0 | 1,119,487 | 1,128,814 | 4.532 s |
| [reevald · Geometric Shapes](https://www.kaggle.com/datasets/reevald/geometric-shapes-mathematics/versions/4) | CC0 | Gallery | 131,213,443 | 100 | 12 | 0 | 63,533 | 437,389 | 5.578 s |
| [gpiosenka · Butterflies and moths](https://www.kaggle.com/datasets/gpiosenka/butterfly-images40-species/versions/13) | CC0 | `butterflies and moths.csv` | 426,643,613 | 100 | 9 | 65,536 | 260,638 | 687,096 | 8.344 s |

Five synthetic images exceeded the pixel limit. The butterfly dataset matched all 100 image paths, including paths beyond the visible list. The time reserve stopped further reads after nine pictures. These are samples in file order. They cannot establish the distribution or quality of an entire collection.

## Repeat the checks

Use the [setup guide](../../../README.md) and run the following from the project root.

```powershell
.\.venv\Scripts\python.exe manage.py test mosaic
npm.cmd --prefix web run build
npm.cmd --prefix web test
.\.venv\Scripts\python.exe -m mosaic.live.check --images
```

The last command uses the first four public editions and reports aggregate measurements. The larger butterfly run was a separate check. Chrome verified the first four at widths of 1,360, 375 and 320 pixels. The checks covered decoded thumbnails, filters, matching details, byte totals and absence of direct browser requests to the providers. In-memory examples also exercised duplicate references, ambiguous paths, restricted files, invalid images, metadata removal, rotated JPEG and WebP files, JSONL and a Parquet selection beginning at row 36.
