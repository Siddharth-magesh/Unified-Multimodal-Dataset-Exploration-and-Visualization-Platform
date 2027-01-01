# Open a dataset by pasting a URL or adding a prefix

**Agreed for Release 01 under [D13](../../coordination/decisions.md).** Readers will have two ways to open a Hugging Face or Kaggle dataset.

- **Paste.** Copy the original public dataset URL and submit it in the MOSAIC link field.
- **Prefix.** Edit the address in the browser to open the same dataset directly in MOSAIC.

The examples use `mosaic.example` as a placeholder. No domain has been chosen and these shortcuts are not live.

## One edit for either provider

Insert `mosaic.example/` immediately after `https://`. Keep the entire provider path, including any supported edition.

| Provider | Original URL to paste | Prefixed URL in the browser |
| --- | --- | --- |
| Hugging Face | `https://huggingface.co/datasets/habibCSEBRUR/retail-product-vision-200gb` | `https://mosaic.example/huggingface.co/datasets/habibCSEBRUR/retail-product-vision-200gb` |
| Kaggle, illustrative | `https://www.kaggle.com/datasets/owner/dataset-name` | `https://mosaic.example/www.kaggle.com/datasets/owner/dataset-name` |

The prefixed link sends the browser to MOSAIC. The remaining path identifies the provider and dataset. Both methods lead to the same selection and [first preview behavior](../experience/page_behavior.md). Opening a link should never start a full download. The retail example returns [metadata only](../../releases/01_inspection/live_results.md).

## Inspect another public dataset

A public dataset page with an owner and dataset name on either provider can open an [automatic preview](../../releases/01_inspection/automatic_previews.md). MOSAIC checks access, identity, version and terms, then looks for supported files. A single eligible record file in a complete list opens immediately. If there are several choices or the list is partial, choose **Preview** beside one. Search applies only to the files shown.

Use **Browse files** to return to the list after a successful preview. Each new selection checks the edition and permission again. If the file cannot be sampled safely, read the reason above the list. **Transfer details** includes any bytes used to check the file. For [ZIP and GZIP](../../releases/01_inspection/compressed_previews.md), the expanded sample size is shown separately from network traffic. Select the listed file even when Kaggle delivers it in a ZIP.

For [multi-file ZIPs](../../releases/01_inspection/archive_exploration.md), select **Preview** by the ZIP file or use **Browse dataset ZIP** on an eligible Kaggle listing. Search inside the archive and choose a file. **Browse ZIP contents** lets you change the selection. Reopening an edition link requires choosing the file again.

A complete image collection can open as a gallery. For partial lists, choose **Preview images**. A supported table with an explicit image path can open [records and images together](../../releases/01_inspection/image_previews.md). Select a thumbnail for its row. Switch to **Records** for rows outside the first 12 positions.

## Reopen an edition

Use **Copy version link** next to the source details. This copies a provider address. If the browser blocks copying, MOSAIC displays the address for manual selection. The link identifies the edition. Select the file or split again if asked. Filters and previous results are temporary.

| Provider | Accepted edition path after the dataset name | Example |
| --- | --- | --- |
| Hugging Face | `/tree/<full revision>` or `/commit/<full revision>` with all 40 lowercase hexadecimal characters | [Fashion-MNIST tree](https://huggingface.co/datasets/zalando-datasets/fashion_mnist/tree/531be5e2ccc9dba0c201ad3ae567a4f3d16ecdd2) |
| Kaggle | `/versions/<number>` with the current version number | [Fashion-MNIST version 4](https://www.kaggle.com/datasets/zalando-research/fashionmnist/versions/4) |

The [catalogue](../../../mosaic/live/catalog.py) lists the editions with reviewed previews. Other file overviews check the requested edition against the current provider metadata. Opening a dataset page and then choosing a part attaches that edition to the next request. A pasted or prefixed edition stays fixed while switching parts. Branch names, shortened revisions, other versions, direct file links, credentials, query parameters and fragments are unsupported. If an edition is unavailable, MOSAIC stops. Selecting a different edition requires a new choice. See [verification results](../../releases/01_inspection/source_review.md).

## Why appending `-visual` behaves differently

With `https://huggingface.co/datasets/habibCSEBRUR/retail-product-vision-200gb-visual`, the browser still visits Hugging Face. It receives a request for a different dataset name. That name might exist. Removing the suffix automatically could take the reader to the wrong dataset.

For that exact edit to work in ordinary browsers, Hugging Face would have to support the shortcut. An installed browser extension could recognize it locally, but people opening the same URL elsewhere would still reach Hugging Face. A safer extension design would offer an explicit **Open in MOSAIC** action and leave every real dataset name intact.

## What to verify for both methods

- Pasting the original link and opening the MOSAIC shortcut should lead to the same [inspection page](inspect_a_dataset.md). Check each provider separately in a browser without extensions or provider accounts.
- Keep the provider name, owner, spelling and full dataset name, including a real name ending in `-visual`. Never substitute a similarly named dataset.
- Accept only supported dataset page and edition paths on the two provider domains. Limit records to reviewed files and files that pass the automatic display checks. Reject unknown destinations and links containing credentials. Keep private parameters out of shared links and logs.
- Preserve any supported version or selection explicitly. Explain an unsupported selection before opening another edition. A link to the current edition can show different data later.
- Apply the [same access and size limits](../../releases/01_inspection/source_review.md) to every entry point. When no preview is allowed, show the permitted information and point back to the provider.
