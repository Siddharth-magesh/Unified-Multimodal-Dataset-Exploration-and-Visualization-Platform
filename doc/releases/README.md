# Release map

**Release 01 will focus on dataset exploration and visualization from a URL.** All four audiences will share one experience with several levels of detail. Tables, text, images and their combinations are in scope. Later release priorities remain open. Both Hugging Face and Kaggle must support every agreed exploration task on eligible public data without provider sign-in. Start with a free preview and automatic charts. Invited readers can sign in to try larger samples. See [decisions D07–D22](../coordination/decisions.md).

Each row represents a **full product release**. Each release includes product research, design, implementation when authorized, user trials, launch and follow-up. No row represents a single prompt, a time estimate or a commitment to a date.

## Choose and inspect data

| Phase | What people can do by release | What it needs |
| --- | --- | --- |
| [01 · Dataset exploration and visualization](01_inspection/README.md) | [Paste or prefix](../product/journeys/dataset_links.md) a Hugging Face or Kaggle dataset URL for a limited automatic preview of tables, text and images. Follow the links between parts of a record. | Tasks for each audience, relevant views, [provider reviews](01_inspection/source_review.md), access rules and limits. |
| [02 · Find datasets](02_discovery/README.md) | Search across sources and open a result with the same evidence as a pasted link. | Source identity and inspection from 01 plus permission to search each provider. |
| [03 · Compare candidates](03_comparison/README.md) | Compare two datasets or revisions and identify differences, possible overlap and limits. | Two independently verified selections from 01. Search from 02 provides another way to choose candidates. |

## Explore more kinds of records

| Phase | What people can do by release | What it needs |
| --- | --- | --- |
| [04 · Image annotations and comparisons](04_images/README.md) | Inspect marked objects, check annotation quality and compare image collections. | Image previews and linked records from 01, comparisons from 03. |
| [05 · Audio, speech and video](05_media/README.md) | Review recordings together with transcripts, frames and time-based annotations. | Linked records from 01 and limits on media reads. |
| [06 · Time and place](06_time_and_place/README.md) | Inspect trends, gaps and spatial coverage without hiding uncertainty or exposing sensitive locations. | Sampling and unit rules from 01 and comparison rules from 03. |
| [07 · Graphs and 3D](07_graphs_and_3d/README.md) | Inspect connectivity and spatial structures, including what a reduced view leaves out. | Linked selections and size limits from 01 and spatial conventions from 06. |

## Investigate relationships and changes

| Phase | What people can do by release | What it needs |
| --- | --- | --- |
| [08 · Research and origins](08_relationships/README.md) | Trace sources, derivatives, models, papers, benchmarks and notebooks with evidence for each link. | Stable identities from 01–02 and overlap evidence from 03. |
| [09 · Search by meaning](09_semantic_search/README.md) | Discover relevant datasets and examples when names differ, and inspect why items look similar. | Search from 02, evidence from 08 and approved data for each supported type. |
| [10 · Ask about data](10_questions/README.md) | Ask questions and verify answers against scoped facts and computed results. | Trusted profiles, comparisons and links. Search from 09 helps find relevant evidence. |
| [11 · Track change](11_monitoring/README.md) | Review historical differences and monitor named datasets for meaningful changes. | Version tracking from 01, comparisons from 03 and permission to retain history. |

## How to use this map

The order after Release 01 can change. For example, a researcher tracking a benchmark could need 11 as soon as comparisons work. If people need to inspect marked objects early, the annotation work in 04 could move forward. Dependencies in the last column show what must still be addressed if the order changes.

Every release inherits [the release process](../coordination/release_process.md), [success measures](../product/success_measures.md), [rights and privacy rules](../data/rights_and_privacy.md) and [operating expectations](../operations/running_a_release.md). Apply them from the first release. Keep earlier tasks working when a new type is added. State which views, comparisons and searches support the new type, and label gaps.

Each release folder holds its proposed scope. Expand the next agreed milestone into [work items](../coordination/templates/work_item.md) as evidence arrives. Keep the actual [active phase](../agent/current_phase.md) separate from the roadmap.
