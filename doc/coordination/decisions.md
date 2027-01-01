# Decisions and proposals

## Agreed directions

These come from the project brief and the owner's planning request. They apply across releases.

| ID | Direction | Consequence |
| --- | --- | --- |
| D01 | Understand the product before choosing implementation tools. | [Research notes](../research/README.md) compare options. No tool is approved by being listed. |
| D02 | Each phase is an entire release. | Plan multiple [milestones and reviews](release_process.md). Keep the current state visible between sessions. |
| D03 | Keep planning in Markdown and make the working rules easy for new agents to find. | [AGENTS.md](../../AGENTS.md) routes readers to the shared instructions. |
| D04 | Use `snake_case`, explicit types, structured code and deliberate exception handling. | Follow [coding style](../agent/coding_style.md) and [recovery rules](../agent/exceptions.md) when the build starts. |
| D05 | Keep useful tests, remove waste and require checks with real consequences. | Apply the [test removal process](../agent/testing.md) and [GitHub review rules](../agent/github_checks.md). |
| D06 | The owner has identified a Drive folder for large project data. | Use the [storage guide](../data/storage/project_drive.md). Permission to store a particular dataset still depends on its terms. |

## Release decisions

### D07 · Explore and visualize one dataset first

On 2026-12-31 UTC the project owner chose **dataset exploration and visualization** for [Release 01](../releases/01_inspection/README.md). The user starts with a dataset URL and explores its contents interactively. The alternatives were search across repositories, comparison of several candidates, or all three together.

This gives the team a way to validate how people interpret a chart and inspect the examples behind it. Users still need a link to begin. Revisit that starting point if the intended audience cannot identify a candidate before using MOSAIC. D09 settles the data types. D10 identifies the priority sources. D19 settles automatic views.

### D08 · Serve all four audiences in Release 01

On 2026-12-31 UTC the project owner chose a shared experience for machine learning engineers, data scientists, researchers and students over targeting one group first. People can explore a dataset at basic, intermediate and advanced levels of detail. For example, a reader could move from a label count to individual examples and then check how the count was calculated.

This broadens the [release review](../releases/01_inspection/acceptance.md). Check each audience separately and revisit the presentation if beginners lose context or experienced users struggle to reach the evidence. D17 and D22 settle trial access. The participant count remains open.

### D09 · Include tables, text, images and their combinations

On 2026-12-31 UTC the project owner chose all three types for [Release 01](../releases/01_inspection/README.md). A user can inspect each kind on its own or together, as in a row containing a category, a message and a screenshot. The other options covered tables and text alone, added audio and video, or included every type in the vision.

This moves image previews, permissions and correct pairing into the first release. A provider that lists images without exposing their links to individual records may leave a gap. Check [source coverage](../data/sources/candidates.md) separately for each provider in D10. Revisit the source plan if it cannot support the agreed data types within the allowed limits.

### D10 · Prioritize Hugging Face and Kaggle links

On 2026-12-31 UTC the project owner selected **Hugging Face and Kaggle** for [Release 01](../releases/01_inspection/README.md). The alternatives were Hugging Face alone or a wider group including OpenML and other repositories.

Someone with a link from either provider should have a consistent way to inspect one dataset. Each provider needs independent checks for access, version selection, preview limits and linked images. The [documentation review](../releases/01_inspection/source_review.md) identifies differences. D11 settles provider access. D12 requires the same coverage on each provider. Revisit coverage if permission or transfer limits prevent a usable preview.

### D11 · Explore public data without provider authentication

On 2026-12-31 UTC the project owner chose public datasets that MOSAIC can read without signing in to Hugging Face or Kaggle. Release 01 excludes account connections, files that require approval or consent, and private datasets. This applies even if the reader already has personal access.

With a public listing and restricted files, show the [permitted details and access instructions](../releases/01_inspection/source_review.md). Readers must use the provider for restricted examples. This keeps provider credentials out of the first release. Revisit in a future release if target users depend on restricted data. Admission to a MOSAIC trial is a separate question.

### D12 · Require full coverage on both providers

On 2026-12-31 UTC the project owner required the same exploration capabilities on **both Hugging Face and Kaggle** for eligible public datasets. Each provider must independently demonstrate tables, text, images and linked records. A linked example on one provider cannot fill a gap on the other.

This makes the experience predictable for people arriving from either site. A missing capability on either provider blocks Release 01. Track the [eight cases](../releases/01_inspection/source_review.md) independently and resolve any gap before launch. D11 still applies. File formats and resource limits need their own review.

### D13 · Accept pasted URLs and a URL prefix

On 2026-12-31 UTC the project owner selected [two ways to open a dataset](../product/journeys/dataset_links.md) for Release 01. Paste the original Hugging Face or Kaggle URL into MOSAIC, or insert the MOSAIC domain and a slash after `https://`. Both paths must preserve the same provider, owner, dataset name and supported selection.

Readers can share a direct link without installing anything. The prefix needs a public MOSAIC domain, which remains undecided. Domain replacement and a browser extension are outside Release 01. Revisit those alternatives if readers struggle to use the prefix.

### D14 · Load a limited preview automatically

On 2026-12-31 UTC the project owner chose [automatic previews within limits](../product/experience/page_behavior.md) for both providers and both ways of opening a link. The alternatives were to wait for an explicit request for every example or to start comprehensive analysis automatically.

Show available dataset details and structure. Preview a clear, permitted selection with suitable charts. Ask the reader to choose when the link leaves several possibilities. A small preview can still require a large transfer, so stop when limits cannot be enforced. Expensive analysis requires an explicit request. Never download the entire dataset automatically.

This gives readers early evidence without silently committing them to a large operation. Revisit the limits if trials show slow starts or misleading results. D18 and D20 establish larger samples and automatic preview limits.

### D15 · Offer MOSAIC’s own subscription plans

On 2026-12-31 UTC the project owner chose [MOSAIC subscriptions](../product/subscriptions.md) for paid capabilities. Readers would subscribe through a MOSAIC account. The alternatives were to use an existing subscription with another service or offer both models.

MOSAIC will define what a plan covers and take responsibility for explaining usage, renewals and cancellations. D11 continues to govern dataset access. D17 sets the free V1 trial. Future pricing, paid allowances and the date for billing remain open. Review those choices against measured demand and costs.

### D16–D22 · Version 1 choices

On 2026-12-31 UTC the project owner chose all seven directions below for [Release 01](../releases/01_inspection/README.md).

| ID | Choice and effect | Alternative and reason to revisit |
| --- | --- | --- |
| D16 | Use [Django and Django Ninja](../research/technology/v1_recommendation.md) for the Python server. Keep requests typed and use Django for account permissions. | FastAPI and Pydantic could reduce initial setup if the service no longer needs its own accounts. |
| D17 | Offer a free guest preview. Invited readers sign in to MOSAIC for a [free advanced trial](../product/subscriptions.md). Declining leaves their preview intact. | Taking payments at launch adds billing support. Waiting on all accounts would limit what the trial teaches about usage. Review pricing after measuring costs. |
| D18 | Allow larger samples on request, up to 1,000 records in total. A sample of 600 is labeled as 600. | Whole-file analysis requires evidence of completeness and cost. Revisit if audience tasks require exact totals. |
| D19 | Use automatic charts, linked filters, details and galleries. Selecting missing topics reveals the corresponding requests. | A custom chart builder adds controls. Reconsider if suggested views repeatedly hide useful questions. |
| D20 | Start both entry methods and providers with the [balanced preview](../releases/01_inspection/build_plan.md) of up to 100 records, 12 thumbnails, 10 MiB and 10 seconds. Stop when a relevant limit is reached. | The lighter option halves each ceiling. Compare it if useful previews take too long or cost too much. |
| D21 | Keep [exploration temporary](../data/storage/retention.md). Discard preview data at the end of use. Keep account and usage records separate from exploration history. | Saving links and filters on the device could help repeat visits. Revisit if readers need that and can control deletion. |
| D22 | Build locally, then invite readers to an online trial after reviewing costs and readiness. | Local-only testing would miss real hosting behavior. A public launch before a small trial would increase operating risk. Review expansion after the trial. |

## Proposals awaiting review

| Choice | Proposed starting point | What could change it |
| --- | --- | --- |
| Trial operation | Evaluate Render and five larger requests per invited reader per day. | Verify host limits, privacy, costs and reader needs before committing. |
| Later release order | Add discovery and comparison after inspection. Extend views, research links, AI and monitoring in later releases. | A research group may need object annotations earlier. A team tracking a recurring benchmark may need version history earlier. |
| Trial participants | A small group drawn from all four audiences. | Users who require private data would change permissions, storage, budget and launch criteria. |

## Recording future decisions

Give a consequential decision a stable ID, date, decision maker, affected releases and the question it resolves. Record alternatives considered, evidence, the chosen behavior, an example, the cost of the choice and when to reconsider it. Link the affected document and update the relevant queue item.

When a choice changes, mark the previous entry as replaced and link both ways. Keep rejected alternatives with their reasons so a new contributor does not repeat the investigation. Keep unresolved questions in the [brief](../README.md).
