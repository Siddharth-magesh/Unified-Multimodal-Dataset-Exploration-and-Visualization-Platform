# Dataset sources and coverage

A source can support discovery, metadata, previews, full analysis and history to different degrees. Claim only the operations that have passed a [source review](onboarding.md). Hugging Face and Kaggle are the [Release 01 priorities](../../releases/01_inspection/source_review.md). The remaining sources are candidates for later work. Current quotas, prices and integration behavior still need verification.

| Candidate and official starting point | Why investigate it | Main question that could rule it out |
| --- | --- | --- |
| [Hugging Face datasets](https://huggingface.co/docs/hub/datasets) and [Dataset Viewer](https://huggingface.co/docs/dataset-viewer/index) | A candidate for tables, text, images and records combining them. | Can we inspect an image and its caption at the same revision as the row, with permission and within a limited read? |
| [Kaggle](https://www.kaggle.com/docs) | Datasets with versioned files, tables and media. | Can we preview the selected file within limits and verify which rows, descriptions and images belong together? |
| [OpenML](https://docs.openml.org/) | Additional structured data, target fields, versions and known tasks. | Which operations are possible for tables, and where would we need another source for images and linked examples? |
| [GitHub repositories](https://docs.github.com/en/rest/repos) | Versioned descriptions, files and research code. | How can a user identify the authoritative data files among generated outputs, pointers and links? |
| [Zenodo](https://developers.zenodo.org/) and academic repositories | Published versions, permanent research references and related papers. | Can we distinguish an identifier for a whole collection from one for a specific edition? |
| Domain catalogues, such as [USGS](https://www.usgs.gov/products/data) | Specialist time series, location information and scientific units. | What field meanings, precision limits and access conditions need expert review? |

## What would count as coverage?

Review the cases below separately for Hugging Face and Kaggle. The [provider notes](../../releases/01_inspection/source_review.md) describe what each guide confirms and what a trial still needs to demonstrate.

| Case | Evidence to collect from the same edition of a dataset |
| --- | --- |
| Table alone | A permitted selection with known field meanings, row counts and missing values. |
| Text alone | A document whose original content and length can be checked against the displayed excerpt. |
| Images alone | A preview with known display rights, clear transfer limits and a distinction between thumbnail size and any available original size. |
| Combined record | A source-defined link between fields, text and images that survives selection changes and a failed image read. Separate examples from unrelated datasets cannot establish this. |

Record support for each case by source. Under [D12](../../coordination/decisions.md), every case must pass on each provider. A missing example leaves that case unverified and blocks launch. Review public documentation or an invented response for restricted cases. Never try to bypass a restriction.

Compare the time to identify the right edition, completeness of terms, how many bytes a preview needs, whether a selection is repeatable and the quality of the fallback. A provider that cannot meet a required permission or size limit cannot win on convenience.

## Later search choices

- **Ask each source when the user searches.** Fresh answers where available. A slow or unavailable source can delay or limit results.
- **Keep an approved catalogue of descriptions.** More consistent search and filters. Requires rights to keep and refresh descriptions, and a way to honor removals.
- **Combine both.** Search saved descriptions and verify current access on opening. Show when the description was last checked. This adds reconciliation work and can leave stale listings.

Choose after observing search demand, limits and data rights. Keep publisher facts separate from our interpretations.
