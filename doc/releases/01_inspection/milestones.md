# Release 01 milestones

Each milestone is a body of work. Split it into research, decisions, delivery and review as needed. Before implementation, use the [planning queue](../../agent/next_work.md). Reuse the results of that work here.

## M01 · Prove the user need

- Observe how intended users choose a dataset today. Capture a successful decision, a rejection and a case where evidence was missing.
- Review one task per audience. Include examples of a table, a text collection, an image collection and a record combining the three. Agree on explicit limits and what the trial must show.
- **Review evidence.** A person outside the project can walk through the chosen example and tell what the release leaves for later.

## M02 · Establish what can be read

- Review [Hugging Face and Kaggle](source_review.md) separately for terms, supported links, revisions, files, configurations and splits. Check each operation without provider credentials. Record what is publicly accessible, permitted for display, restricted or unknown.
- Compare permitted examples with the original listing. Document source-specific gaps and fallback behavior. Define transfer, time and retention limits before reading records.
- Check the right to display images separately from descriptions. Define limits for file size, total pixels, memory and how much may be read for a single selection.
- **Review evidence.** [Source assessments](../../data/sources/onboarding.md) for both providers, recording the outcome for each type, a combined record, a rejection case and independently verified counts. Depends on M01.

## M03 · Open the right dataset

- Check [pasting and prefixing](../../product/journeys/dataset_links.md) on each provider. Cover supported version links, invalid addresses, source changes and partial details. Keep original source names, terms and observation time available.
- Switch between Hugging Face configurations and splits, Kaggle versions and files, then between providers. Decide what to clear and how to prevent a delayed result from overwriting the current choice.
- **Review evidence.** Both methods open the same dataset and preserve any supported version and selection. An observer can identify the active version and selection after rapid changes and a failed read. Depends on M02.

## M04 · Inspect permitted records

- Apply the [automatic preview rules](../../product/experience/page_behavior.md) for both opening methods. Check that ambiguous choices wait for input and that a clear selection loads within limits.
- Verify the total transfer and memory used across records and linked images. Plan cancellation, partial rows, missing fields and nested records.
- Review a standalone table, text collection and image gallery separately. Distinguish a display limit from the amount used for analysis.
- Open a linked record. Keep captions, labels and images attached to the right record across sorting, filtering and partial reads. Preserve permitted text if an image is unavailable.
- **Review evidence.** A known sample matches the source and stops within agreed limits. Restricted files reveal no records. A restricted image leaves the permitted parts of its row intact. Depends on M03.

## M05 · Explain the data

- Agree on the definitions in [tables and text](../../analysis/views/tables_and_text.md) and [images and paired records](../../analysis/views/images_and_pairs.md). Check them against hand-counted examples.
- Distinguish counts of records, image references and viewable images. Only show original dimensions when verified.
- Generate initial charts from available evidence without starting expensive analysis. Connect charts, summary counts and examples. Explain excluded records, filters and selection methods in plain language.
- **Review evidence.** Users can reproduce a count, identify its denominator and describe what they cannot infer. Depends on M04.

## M06 · Review the complete experience

- Repeat the journey with keyboard navigation, a narrow screen, a slow source, unknown terms, cancellation and a changed revision.
- Check safe logging, temporary file removal, spending limits, support instructions and how to stop the release. Complete the [acceptance cases](acceptance.md).
- **Review evidence.** Record results, blockers, corrections and repeat checks. Verify all eight [provider cases](source_review.md), including their failure states.

## M07 · Trial, release and follow-up

- Observe first-time users from all four audiences against the [success measures](../../product/success_measures.md). Compare performance and costs with agreed limits.
- Decide whether to release, limit the audience or hold. Share supported inputs, known limitations and support steps with the intended users when authorized.
- **Review evidence.** A documented decision, responsible owner, first follow-up results and any unresolved issues assigned to future work. Completing the trial alone does not close the release.
