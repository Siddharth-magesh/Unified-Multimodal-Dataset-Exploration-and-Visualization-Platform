# B03 · Connected views on public samples

On 2026-12-31 Codex verified the local explorer with eight public dataset editions and a ninth listing that permits metadata only. The [provider review](source_review.md) separates table, text, picture and linked-record evidence. These are tests of specific editions. They establish neither general URL support nor readiness to host the service.

## Try the changes

Follow the [local setup guide](../../../README.md). **Find a dataset** filters the reviewed list already in MOSAIC. At narrow widths, open **Datasets** in the header first. The search box beside **Records** filters only the active sample.

1. Open [Palmer Penguins](http://127.0.0.1:8101/huggingface.co/datasets/SIH/palmer-penguins). Choose **Sex** as the category field. Select **Missing** to inspect incomplete records. Clear the filter and change the measurement to **Bill length mm**. Select the missing count or a bar.
2. Open [US flights](http://127.0.0.1:8101/www.kaggle.com/datasets/usdot/flight-delays). Select an airline and a range of departure delays. Open any row to see original field names. Clearing these filters makes no provider request.
3. In [Synthetic Shapes](http://127.0.0.1:8101/huggingface.co/datasets/amirali1985/synthetic-shapes-3x6x7) or [Prompt2Image](http://127.0.0.1:8101/www.kaggle.com/datasets/ihelon/prompt2image), filter by text length. Open a picture and note its row number. Close the dialog, switch to **Records**, sort by text and inspect that row. Its picture and description stay together. The Kaggle text is the generation prompt. A prompt can describe something absent from the generated image.
4. In either Fashion-MNIST edition select **Not loaded** to see which row labels sit beyond the thumbnail limit. Use **Records** for those fields. A failed image retains its position and text.

## Reading the charts

Each tile counts one preview row. Tiles are grouped by value. Select the corresponding labeled bar with Enter or Space to apply the same filter. When a field contains more than six different values, the chart shows the five most frequent and groups the rest under **Other values**. Missing and shortened fields stay separate. The percentages always use the original preview. The number in **Records** counts the intersection of the active filters and search.

Measurements exclude blanks and shortened or invalid values. Text length counts Unicode code points, including spaces, in complete, nonblank fields. Negative numbers and zero remain valid. The selected measurement and category determine which columns stay visible on a phone. Row details keep all returned fields. Numeric ranges use whole units for integer samples and tenths for the reviewed decimal measurements. Each range includes its lower bound and ends before the next lower bound.

## Reproducible observations

Run `.\.venv\Scripts\python.exe -m mosaic.live.check` for the network check. It requests each known selection directly. The table records provider response bodies, including metadata for this request. The times include worker startup on Windows. They exclude browser rendering and any earlier split list. These are single measurements. See [B02](live_results.md) for the earlier list costs and rights reviews.

| Source | Rows | Pictures | Sample bytes | Total bytes | Time in ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hugging Face · Palmer Penguins | 100 | 0 | 20,486 | 22,671 | 1,094 |
| Kaggle · US flights | 100 | 0 | 65,536 | 70,473 | 1,250 |
| Hugging Face · Cosmopedia | 41 | 0 | 195,698 | 226,229 | 1,157 |
| Kaggle · Clothing reviews | 100 | 0 | 65,536 | 75,537 | 1,313 |
| Hugging Face · Fashion-MNIST | 100 | 12 | 73,821 | 77,410 | 1,359 |
| Kaggle · Fashion-MNIST | 100 | 12 | 65,536 | 82,336 | 1,312 |
| Hugging Face · Synthetic Shapes | 10 | 10 | 237,687 | 240,202 | 1,234 |
| Kaggle · Prompt2Image | 5 | 5 | 1,812,381 | 1,822,260 | 4,234 |
| Hugging Face · Retail Product Vision | 0 | 0 | 0 | 4,830 | 953 |

The automatic limits remain 100 rows, 12 pictures, 10 MiB of provider content and 10 seconds. The reader runs under a 512 MiB memory limit. It keeps data in memory, verifies the requested edition and does not fall back to downloading a dataset. A small sample may be biased. A JSON viewer can use more bytes than a small CSV.

## Additional rights and pairing review

Codex checked the following public source cards and listings on 2026-12-31 for temporary local display and sample counts. The [catalogue](../../../mosaic/live/catalog.py) pins each edition and license. Recheck attribution, terms, access, content suitability and removal procedures before hosting. This review does not authorize publishing a copy, retaining records, training models or sending samples to external services.

| Source and edition | What the reader does |
| --- | --- |
| [Palmer Penguins](https://huggingface.co/datasets/SIH/palmer-penguins) · `e13dbb8b1feeec1416b0a3d949e2fa38ab74975a` · CC0 1.0 | Allison Horst, Alison Hill and Kristen Gorman. Reads eight fields from 100 of 344 records in `default/train`. The 15,241-byte source file was never requested. The viewer response was larger. |
| [Synthetic Shapes](https://huggingface.co/datasets/amirali1985/synthetic-shapes-3x6x7) · `647fb3e960bb51968464dc68694a35dfa467506b` · MIT | The publisher amirali1985 describes generated geometric shapes. Read the text and raster preview from one row in `default/train`. Check host, revision, part, row and image field. Accept only a 224 × 224 RGB JPEG or PNG. Omit embeddings. No SVG or provider code runs. |
| [Prompt2Image](https://www.kaggle.com/datasets/ihelon/prompt2image) · version 3 · CC0 | Yaroslav Isaienkov lists generated images and prompts. Read bytes 0–511 of the 947-byte `prompts.csv`. Require a six-digit `imgId` that matches exactly one basename in the complete file list. Verify the destination path for this edition and size before decoding an individual PNG. Each of five source images measured 512 × 512. Strip metadata and resize to at most 320 pixels. The sample includes the selected picture files in full. |

The old art illustration candidate was left out because the original publisher’s reuse terms could not be verified. Retail Product Vision remains metadata only. A class label, source description and generation prompt have different meanings. A separate test with independently authored captions would provide additional evidence of caption quality.

## Verification and remaining work

- Ten offline backend checks passed. Invented gated and oversized responses stopped before any image read. Ambiguous IDs, wrong files and incorrect row links kept their original records without a substituted image.
- Seven offline Chrome workflows passed, including combined filters on negative values, zero and missing cells. The production build passed with two existing Zod comment warnings.
- In live Chrome checks both opening methods worked on the reviewed editions. The highest length range returned three shapes and two generated pictures. After filtering and sorting, the gallery and row details returned the same image and text. No extra preview reads or direct browser requests to providers occurred during inspection.
- Checked page width at 320, 375, 390, 600, 768, 990, 1024, 1121, 1280 and 1440 pixels with invented data. No page overflow occurred. No user study or production load test has run.

[P03](../../agent/next_work.md) has since verified [edition links](source_review.md). Additional file formats and field types remain open. Look for independent human captions if evaluating caption accuracy. Review rights afresh for every additional source.
