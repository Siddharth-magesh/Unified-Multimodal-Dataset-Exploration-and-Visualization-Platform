# Release 01 acceptance examples

These are proposed review scenarios using invented data. Use them to decide what needs proof. They do not prescribe one automated test per row.

## A hand-checkable example

Assume the publisher reports 100,000 training rows. The preview contains the first 100 in date order. Of those, 51 concern billing, 42 concern delivery and 7 have no topic label.

- The counts add to 100. Seven of 100 previewed rows lack a label. Among the 93 labeled rows, 51 are billing. Display the denominator used for each number.
- A missing-label filter should reveal seven rows when all preview rows are viewable. Clearing it restores the original 100.
- The statement “7% of the entire training set lacks a label” is unsupported. Ask a first-time reader what they can infer. If the page invites that conclusion, revise it.

## Seven requests with linked images

Use the seven requests without topic labels from the example above. The invented publisher links each screenshot to a request by ID and supplies a caption for each image.

| Request | What the source lists | Expected result |
| --- | --- | --- |
| A | Two screenshots with different captions | Two previews with the correct captions under one request |
| B | One image that fails to load | A clear failure at B, with any permitted caption still linked to B |
| C | One square thumbnail of a photo whose original dimensions are unknown | One preview under C. Original dimensions stay unknown. |
| D through G | Four requests with no attachments | Four valid text records with no image failure |

The filter still contains **7 requests**. Three requests reference **4 images** in total. **3 previews** are visible and one failed. Reorder the requests, then clear and reapply the filter. Verify that no caption moved to the next picture and that an image arriving late cannot appear in the wrong row.

## Independent previews

- **Table only.** Filter a number column containing a valid zero and a blank. They must produce different results.
- **Text only.** Select a group by document length. Shortening excerpts on screen must leave the original measurement unchanged.
- **Images only.** Open an unlabeled collection. Verify that the gallery works without a text field, a blocked image stays hidden and an oversized file stops safely. Check the same selection using the keyboard and a readable list of available details.

## Opening links from both providers

For each of the [eight coverage cases](source_review.md), open the same public dataset twice while signed out. First paste its original URL into MOSAIC. Then open the [prefixed URL](../../product/journeys/dataset_links.md) in a fresh browser tab. Compare the provider, owner, dataset name, version, selection and initial preview behavior. Record both outcomes together.

- For a supported version or split link, both routes must preserve that choice. If a selection is unsupported, explain the limitation before changing it.
- For a moving link, check the observation time and edition before comparing results. A provider update can change the contents between visits.
- A genuine dataset name ending in `-visual` must stay intact. Both routes must reject unsupported destinations and links containing credentials.

Apply the same restrictions and transfer limits to both methods.

| Situation | What a reader should see |
| --- | --- |
| A Hugging Face preview returns 62 rows, with two shortened messages. | Show 62 previewed rows. If the other 60 messages are complete, a length summary uses those 60 and explains both exclusions. |
| A Kaggle dataset has several versions and files. A selected file is too large to open safely. | Keep the selected edition and filename visible where permitted. Explain the limit and offer another eligible file. Never substitute a different version silently. |
| A public page requires approval or consent for its files. | Show permitted details and direct the reader to the provider. Keep restricted records and charts hidden even if the reader is signed in on the provider’s site. |
| A public table has two image references. One image requires sign-in. | Show both permitted rows and one available image. Keep the restriction beside the correct row. Do not count the restricted image as missing. |
| A previously public file now requires sign-in. | Old thumbnails, rows and derived charts cannot reappear after refresh or a change of selection. |
| A link reveals no public information. | No private details appear. Explain that the dataset cannot be opened without claiming that it is empty. |
| A slow image from Hugging Face arrives after the user opens a similarly titled Kaggle dataset. | Only the Kaggle selection, records and counts appear. Check the reverse order too. Access granted on one provider never carries to the other. |

## Automatic preview cases

Use both opening methods. Apply the [initial limits](build_plan.md) independently on each provider.

| Situation | Expected observation |
| --- | --- |
| A supported link selects one permitted split that fits within limits | Details, examples and a suitable chart appear without a second request from the reader. Show the selected split, how records were chosen and the observed count. |
| Several configurations exist and the link selects none | Show choices and wait. Selecting a configuration and split starts the permitted preview automatically. |
| A small preview would require reading an entire large archive | Show permitted details and the reason a preview is unavailable. No full download or background analysis starts. |
| 100 rows each reference one image, and the other limits allow all 12 thumbnails | Keep all 100 rows. Report 12 loaded and 88 not loaded. Scope measurements to the images actually inspected. |
| A reader cancels the preview or switches datasets | Stop the old work. Late responses cannot refill the new selection or start another read. |

## Trial and privacy checks

- Stop a slow automatic preview at 10 seconds. Stop a fast transfer at 10 MiB even if fewer than 100 rows arrived. Count linked images and retries toward the same budget. Keep only verified partial results and show the limitation.
- Decline sign-in from a filtered preview. Verify that the seven messages remain usable and no larger read begins.
- Request more as an invited reader. Verify that the expanded sample contains at most 1,000 records including any originals, shows the actual count and method, and makes no claim about the entire collection.
- Close the dataset, then reopen the application. Verify that history, filters, messages and thumbnails have not been saved. Check that necessary account and usage information cannot reconstruct a browsing history.

## Harder cases to demonstrate

| Situation | Expected observation | Serious failure |
| --- | --- | --- |
| Identical title from another publisher | The source and dataset ID make the selected listing clear. | A preview from another listing appears. |
| Training request finishes after switching to test | The test scope stays active. Withheld labels are marked unavailable. | Old rows, percentages or filters reappear. |
| A permitted split has no rows | Zero rows, no calculated rates and a way to switch. | A zero rate suggests complete labeling. |
| A preview is blocked | Permitted description stays visible and records stay hidden. | An earlier cached preview leaks through. |
| Source reports a total but sends a partial response | Publisher total and observed count remain separate. | A partial response is presented as a complete scan. |
| Text contains accents, multiple scripts or very long lines | The original text is preserved. Visual shortening and measurement units are explained. | Counts are based on shortened display text. |
| A record contains a nested list | Explain the unsupported field or show a faithful view. | Flattening creates extra examples or loses a label. |
| Source changes during a read | Show one revision or ask to reload. | Counts combine two versions. |
| The user cancels or reaches a limit | Further reads stop within agreed bounds. Temporary work is cleaned up. | Unseen work continues to spend money. |
| A keyboard user selects a chart group | Equivalent controls expose the count and records, with visible focus. | Only hover reveals the result. |

## Four tasks on the same preview

Use the example above with all four audiences. These are proposed tasks for a trial.

| Participant | What they should be able to demonstrate |
| --- | --- |
| Student | Open one message and explain what its topic label means. Explain the difference between the 100 visible examples and the 100,000 reported rows. |
| Machine learning engineer | Find the 93 labeled examples and explain what else they need to know before training on the collection. |
| Data scientist | Select the seven missing labels, inspect the records and clear the filter without losing the original selection. |
| Researcher | Identify the revision, split and selection order needed to reproduce the counts. Flag any missing information. |

Record outcomes separately for each group. Check that moving between levels keeps the same data in view and that every reader can tell when counts cover a sample.

## Review record

Record example, source or invented status, date, version, selected scope, expected and actual outcome, measured resource use and reviewer. Record missing evidence as unverified. Verify all four tasks on each provider as listed in the [coverage table](source_review.md). A missing or unverified case on either provider blocks Release 01.
