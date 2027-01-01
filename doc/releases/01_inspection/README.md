# Release 01 · Dataset exploration and visualization

**Agreed focus.** A user [pastes a dataset URL or adds the MOSAIC prefix](../../product/journeys/dataset_links.md) and explores its contents through interactive visualizations. Machine learning engineers, data scientists, researchers and students share one experience with basic, intermediate and advanced detail. Release 01 covers tabular data, text, images and records combining them. Provide the same exploration capabilities on eligible Hugging Face and Kaggle datasets. All [eight coverage cases](source_review.md) must pass before launch. See [decisions D07–D22](../../coordination/decisions.md).

**Agreed access.** Preview only public content available without provider authentication and permitted for display. If the files require sign-in, consent or approval, show permitted public details and guide the reader to the provider. Release 01 does not connect Hugging Face or Kaggle accounts, collect provider credentials or access private data. See [access cases](source_review.md).

**Agreed first preview.** Automatically show available dataset details, files, configurations, splits and field types. For a clear and permitted selection, [load a limited preview](../../product/experience/page_behavior.md) and draw useful charts from the available evidence. Ask the reader to resolve ambiguous selections. Expensive work requires a request. Opening a link never triggers a full dataset download.

**Proposed outcome.** A person with a known dataset link can decide whether the examples, labels and access conditions warrant further investigation. They can explain what they observed, the part they did not inspect and where to check the original.

## Current build

Use the [local setup guide](../../../README.md) to open Datasets. [B03](connected_views.md) connects category, measurement and length filters to records and galleries on eight editions. [P03](jsonl.md) adds two JSON Lines previews with field types, text lengths and nested values. The [Parquet preview](parquet.md) lets readers choose columns and rows on both providers. The [plain-text reader and file overview](plain_text.md) preserve line numbers for text samples and let readers explore the file lists of additional public datasets. Eligible public links can also open [automatic samples](automatic_previews.md) without a catalogue entry. The [ZIP and GZIP review](compressed_previews.md) covers partial reads and expanded size limits. [Multi-file archives](archive_exploration.md) support directory search, file selection and separate byte counts. [Image previews](image_previews.md) show galleries and pictures linked by a verified file path on both providers. The [B02 measurements](live_results.md) cover the first five live previews. B01 is available as an offline example.

## What exploration could look like

| Dataset | Question a user can answer | Proposed interaction |
| --- | --- | --- |
| Table | Which values are missing or unusual? | Select a range or category in a chart and inspect those rows with their units. |
| Text | What does a typical document look like? | Select a length range and read the original text where permitted. Explain how length was measured. |
| Images | What do these examples show and how much of the collection can I inspect? | Open a gallery, inspect a picture and see available labels, dimensions and preview limits. Allow images without captions or labels. |
| Combined | Which images and captions belong to this record? | Select a row, inspect its linked images and return to the same filtered result. Keep unavailable parts in place. |

## Proposed levels of detail

- **Basic.** Explain what one record represents and show a readable example with its source and selection.
- **Intermediate.** Select part of a chart to inspect the matching examples and identify missing values or unusual patterns.
- **Advanced.** Check the revision, filters, sampling method, exclusions and calculations behind the same chart.

Keep the selection intact as readers explore further. Show limits that affect interpretation at every level. Anyone can use any level.

## Proposed experience

1. After either opening method, identify the source, publisher, version if available, description, terms, files, configurations and splits. Label anything the source does not provide.
2. Use the supported selection from the link or the only available choice. If several choices remain, ask the reader. Show the selected part, sample size and method alongside the preview.
3. Inspect counts, missing values, labels, numeric ranges and text lengths where meaningful. For example, select a bar for missing labels, inspect the matching records, then clear the selection to restore the original view. See the basis of every number.
4. Change the selection without mixing results. Recover from missing access, a slow source or a limit. Return to the original source with an informed decision.

## Free trial and advanced analysis

Preview for free without a MOSAIC account. Under [D17–D21](../../coordination/decisions.md), invited readers can sign in to MOSAIC for a free trial and request up to 1,000 records in total. Keep the sample temporary. Choosing a chart filter or changing the level of detail in the same sample is free. Leave billing, whole-file analysis, a custom chart builder and browser extensions outside Release 01. See [MOSAIC plans](../../product/subscriptions.md).

## Initial limits

Limit each automatic preview to 100 records, 12 thumbnails, 10 MiB and 10 seconds. Stop a read when its limit is reached. Explain partial coverage and keep entries without a picture in the result.

Review [Hugging Face and Kaggle](source_review.md) separately. For Hugging Face, identify the configuration and split when available. For Kaggle, identify the dataset version and selected files. Preserve the provider's original labels. Only call a file a training or test split when the source establishes its purpose.

Keep image previews and correct pairing in this release. The roadmap proposes [Release 04](../04_images/README.md) for inspecting marked objects and comparing image collections.

Defer broad search, uploads, full downloads, multiple dataset comparison, automatic AI answers and scheduled monitoring from this proposed release. Revisit if a task for any audience depends on one of them.

## First build and trial

Begin the [Version 1 build plan](build_plan.md) with a local demonstration using invented data and the [Django and Django Ninja server](../../research/technology/v1_recommendation.md). The owner chose an invited online trial after local development. Track [source and hosting evidence](../../agent/next_work.md) separately.

Before reading actual examples, establish permission and enforce read and storage limits. Before hosting a trial, agree on participants, environment, retention, response targets and spending limit. Identify who can stop the trial and help blocked readers.

## Evidence for release

Work through the [milestones](milestones.md) over separate sessions. Demonstrate the [acceptance cases](acceptance.md) and the [inspection journey](../../product/journeys/inspect_a_dataset.md). Complete a [release review](../../coordination/templates/release_review.md) with actual user results, known limitations and a recovery rehearsal.

If an analysis result is unreliable, withdraw that view and keep safe source details available. If permissions are uncertain, stop displaying affected data. If this leaves any required coverage case unresolved, hold the release.
