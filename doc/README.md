# Project MOSAIC product plan

Help people decide whether a dataset fits their work. They should be able to see where it came from, inspect real examples, compare alternatives and tell how much evidence supports each conclusion.

## In scope

- Bring the [project vision](../README.md) into one place for researchers, engineers, data scientists and students. Cover search, links to known datasets and selection from a catalogue.
- Support different kinds of data, including records that combine several kinds. Keep examples, charts and comparisons tied to the right source and version.
- Connect data with related work, investigate changes over time and explore AI assistance grounded in evidence.
- Treat each phase as a full product release. Divide it into milestones that take several work sessions, with a way to verify each result.
- Keep planning in Markdown. Use [shared rules for contributors and agents](../AGENTS.md) and keep large data [outside the repository](data/storage/project_drive.md).

## Subscription model

**MOSAIC will offer its own [subscription plans](product/subscriptions.md)** for paid capabilities. Subscribers will use a MOSAIC account. A subscription does not grant access to restricted datasets. Release 01 offers a free trial with invited access to larger samples. Pricing, paid features and a billing launch date will depend on evidence from the trial.

## Release 01 · Dataset exploration and visualization

**Agreed focus.** A user provides a dataset URL and explores that dataset through interactive visualizations. The [release plan](releases/01_inspection/README.md) describes one way this could work.

**Agreed audience.** Machine learning engineers, data scientists, researchers and students will share one experience with basic, intermediate and advanced levels of detail. See [tasks for each audience](product/people_and_goals.md).

**Agreed data types.** Release 01 covers tables, text and images, both independently and in combination. When a record contains several parts, users must be able to tell which ones belong together.

**Agreed repositories and coverage.** Both Hugging Face and Kaggle must independently support the same exploration capabilities for eligible tables, text, images and linked records. The [source review](releases/01_inspection/source_review.md) tracks all eight required cases. B03 demonstrated [all eight operations on reviewed editions](releases/01_inspection/connected_views.md). [Edition links](product/journeys/dataset_links.md) work for reviewed versions. Wider file coverage remains open.

**Agreed access.** Release 01 may preview public data that the provider makes available without sign-in, approval or consent and whose terms permit display. If only the description is public, show permitted details, explain the restriction and link to the provider. MOSAIC will not connect provider accounts or open private datasets.

**Agreed ways to open a dataset.** Paste the original URL into MOSAIC or insert the MOSAIC domain and a slash immediately after `https://` in the address bar. Both methods must open the same dataset and preserve supported selections. See [examples for both providers](product/journeys/dataset_links.md).

**Agreed first preview.** Show available dataset details and structure automatically. When the selection is clear and permitted, load a small sample and suitable visualizations within [preview limits](product/experience/page_behavior.md). Ask the reader to choose if several selections are possible. Expensive analysis requires a user request. Opening a link never starts a full dataset download.

## Version 1 decisions

The project owner selected these directions on 2026-12-31. The [decision record](coordination/decisions.md) explains each tradeoff.

| Decision | What the team will build |
| --- | --- |
| D16 · Server | Python with Django and Django Ninja. Django handles MOSAIC accounts and permissions. |
| D17 · Access | Guests preview for free. Invited readers sign in to MOSAIC for free advanced analysis. No payments or automatic enrollment. |
| D18 · Analysis depth | Allow an explicit request for a larger sample of up to 1,000 records. Explain what was inspected. Whole-file analysis is outside V1. |
| D19 · Views | Choose charts from the available data. Keep filters, rows, text, details and images linked. Leave custom chart building for later. |
| D20 · Automatic preview | Stop at the applicable limits of 100 records, 12 thumbnails, 10 MiB total incoming content and 10 seconds. Show what arrived and why anything is missing. |
| D21 · Privacy | Keep exploration temporary. Clear the preview when readers finish. MOSAIC saves no exploration history. |
| D22 · Rollout | Start locally. After checking costs and readiness, invite people to an online trial. |

## Version 1 implementation

**B03 is available locally.** Follow the [setup and verification guide](../README.md) to try fourteen reviewed public dataset pages, including [plain text](releases/01_inspection/plain_text.md), [JSON Lines](releases/01_inspection/jsonl.md) and [Parquet](releases/01_inspection/parquet.md), and the original offline example. See [measured transfers](releases/01_inspection/connected_views.md) and the [build plan](releases/01_inspection/build_plan.md). Public dataset links outside the catalogue can open [automatic record previews](releases/01_inspection/automatic_previews.md) or a file overview when records cannot be shown. The [compressed file review](releases/01_inspection/compressed_previews.md) covers ZIP and GZIP. [Multi-file ZIP exploration](releases/01_inspection/archive_exploration.md) lets readers search an archive and preview an individual text file. [Automatic image previews](releases/01_inspection/image_previews.md) load up to 12 small pictures from the same edition, with or without linked records. Full dataset downloads remain disabled.

Use one web application. The [technical plan](research/technology/v1_recommendation.md) pairs the chosen server with React, TypeScript and Vite for the interface, native charts and TanStack Table for linked views, DuckDB for selected files and Pillow for thumbnails. Add PostgreSQL with accounts and allowances. The initial counts, filters and gallery require no AI model.

1. **Build a local example.** Open the same invented selection by paste and prefix. Select **7 of 100 previewed requests** missing a label. Three requests have four screenshots between them. Three pictures load and one fails. All seven messages keep the right captions. Clearing the filter restores the 100 rows.
2. **Check real sources.** Verify anonymous access, terms, transferred bytes and partial results for Hugging Face and Kaggle. Demonstrate each of the [eight required cases](releases/01_inspection/source_review.md). A listing alone cannot prove support.
3. **Expand and review.** Add automatic views for each type, the signed-in trial and cancellation. Check accuracy, accessibility, cleanup and cost with all four audiences. Prepare an invited trial only after the service can run safely.

See the [build plan](releases/01_inspection/build_plan.md) for the example screen, inputs, limits and checks. The [release map](releases/README.md) places search and comparison in later releases.

## Evidence still needed

The limits are ceilings. B03 measured eight live previews. Broader coverage, representative sampling and production performance still need verification. Evaluate Render as a possible host. Confirm trial allowances, account retention, domain, support owner and monthly budget before going online. The local example needs no paid service or actual dataset.

## Find the right document

| When you need to… | Start here |
| --- | --- |
| Pick up the next piece of work | [Current phase](agent/current_phase.md) · [Next work](agent/next_work.md) |
| Understand users and their decisions | [People and goals](product/people_and_goals.md) · [Measures of success](product/success_measures.md) |
| Walk through an example | [Inspect a known dataset](product/journeys/inspect_a_dataset.md) · [Find, compare and revisit data](product/journeys/choose_and_revisit.md) |
| Design a consistent experience | [Page behavior](product/experience/page_behavior.md) · [Common terms](product/experience/terms.md) |
| Plan a release | [All phases](releases/README.md) · [First release](releases/01_inspection/README.md) · [Release process](coordination/release_process.md) |
| Work with dataset sources | [Source options](data/sources/candidates.md) · [Dataset identity](data/identity_and_history.md) · [Sampling](data/sampling.md) · [Data rights](data/rights_and_privacy.md) |
| Decide which views to offer | [Views by data type](analysis/README.md) · [Comparisons](analysis/comparisons.md) · [Related work](analysis/relationships.md) |
| Evaluate tools or services | [Technology](research/technology/application.md) · [AI models](research/ai/model_candidates.md) · [Online deployment](research/hosting/platforms.md) |
| Coordinate a team | [Working together](agent/collaboration.md) · [Decisions](coordination/decisions.md) · [Risks](coordination/risks.md) · [Running a release](operations/running_a_release.md) |

Each topic has one home. Change the detail there and link to it from other plans. Use the [decision record](coordination/decisions.md) to distinguish agreed directions from proposals.
