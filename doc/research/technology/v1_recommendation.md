# Version 1 technology recommendation

**[Release 01](../../releases/01_inspection/README.md) · Django and Django Ninja selected.** Build one web application. Keep interactions with a small sample in the browser. Give the server control of which public files it reads, how much it reads and when work stops. Start locally with invented data. The owner selected the server in [D16](../../coordination/decisions.md). The [B01 evidence](../../releases/01_inspection/build_plan.md) records the tools actually installed. B02 added HTTPX, bounded CSV processing and Pillow for [reviewed public previews](../../releases/01_inspection/live_results.md). [B03](../../releases/01_inspection/connected_views.md) replaced ECharts with native SVG tiles and labeled HTML buttons for shared keyboard and pointer controls. P03 added [PyArrow for selected Parquet columns](../../releases/01_inspection/parquet.md) inside the isolated reader. DuckDB, persistence and hosting are still future choices. Hosting and spending still require a cost and readiness review.

## What matters most

A reader should be able to filter a chart and inspect the matching message and picture without another trip to the dataset provider. A 200 GB collection should cost no more to open than our preview budget allows. A provider might offer no suitable way to read part of that collection. Say so and keep permitted details available.

For the first working example the biggest savings come from avoiding downloads and repeated reads. The [provider review](../../releases/01_inspection/source_review.md) explains why total dataset size, public visibility and availability of individual records are different facts.

## Server decision and supporting choices

| Area | Proposed choice | Why it earns a place |
| --- | --- | --- |
| Web interface | [React](https://react.dev/) with strict [TypeScript](https://www.typescriptlang.org/) and [Vite](https://vite.dev/guide/) | Keep one selection for the chart, records and gallery. Build static browser files and serve them under the same domain as the application. No second web server in production just for rendering pages. |
| Tables and charts | Semantic HTML, CSS, [TanStack Table](https://tanstack.com/table/v8/docs/introduction) for sorting and filtering, native SVG and HTML for linked charts | Keep control of keyboard navigation. Pair every chart with labeled values, a plain explanation and a table. Start with the views used in the first example. |
| Web server (D16) | Python 3.12, [Django 5.2 LTS](https://www.djangoproject.com/download/) and [Django Ninja](https://django-ninja.dev/) | Django provides [accounts, sessions and permissions](https://docs.djangoproject.com/en/5.2/topics/auth/default/). Ninja describes allowed request and response fields and can publish an OpenAPI description for the browser types. Keep sign-in out of the guest preview. |
| Provider reads | [HTTPX](https://www.python-httpx.org/quickstart/) with separate Hugging Face and Kaggle readers | One place counts transferred bytes across requests, checks destinations, handles cancellation and enforces deadlines. No user credentials or arbitrary remote file addresses. |
| Calculations and pictures | Direct typed counts for small previews. [DuckDB](https://duckdb.org/docs/stable/operations_manual/securing_duckdb/overview) for approved local files and grouped counts. [Pillow](https://pillow.readthedocs.io/en/stable/reference/Image.html) for thumbnails | Avoid a separate analytics server. Add the file reader when a supported file needs it. Limit image dimensions and decoded size before rendering. |
| Stored information | No project database needed for the first invented preview. [PostgreSQL](https://www.postgresql.org/docs/) when accounts and allowances arrive | Record an allowance change and its request ID together so a retry cannot count twice. Keep provider records and temporary files out of this database. |
| Delivery | Use uv for Python and npm for the web interface. Lock dependency versions. Package with Docker for a possible [Render](https://render.com/docs/docker) trial. | One release can contain the browser files and Python server. Check the host's isolation, cleanup, region and price before entrusting it with provider data. |

## Where the alternatives win

| Decision | Why start here | When to change course |
| --- | --- | --- |
| Django with Ninja or [FastAPI](https://fastapi.tiangolo.com/) | Both offer typed interfaces. Django adds configuration and an extra library for the interface. Its account and permission tools support the invited V1 trial. | Prefer FastAPI with Pydantic for a permanently anonymous service or an existing separate account system. Budget for session handling and account administration if added later. Both can use the same readers. |
| React or server-rendered pages | Coordinating multiple filtered views, keyboard focus and late responses warrants browser state. The cost is maintaining Python and TypeScript together. | Reconsider server-rendered pages for a read-only report. A separate Next.js server adds little to this private interactive workspace. |
| DuckDB or simpler counts | A hundred records are easy to count directly. PyArrow reads selected Parquet columns. Revisit DuckDB for grouping larger selections. | Keep direct calculations where they agree and are simpler. Compare Polars on identical permitted files if time or memory exceeds the agreed limits. |
| One deployment or separate workers | Keep one codebase and avoid a permanent job service while a request can finish inside its deadline. | Move file processing to a separately isolated worker if the host cannot enforce limits or a slow task stalls another reader. Compare [hosting options](../hosting/platforms.md) before online use. |

No V1 question here requires an AI model, vector database, GPU, Redis or paid inference. Missing counts, lengths and image dimensions should be reproducible. Revisit [models](../ai/model_candidates.md) for a specific later task with measured benefits.

## Boundaries that protect readers

- The web server maps known provider identifiers to reviewed public operations. Check every redirect. Do not let filenames, record contents or pasted links choose arbitrary network destinations. Prevent storage of full links in application and hosting logs.
- Give the file reader only the approved bytes or a private temporary file. Disable arbitrary network reads, extensions and user-written queries. Keep credentials out. Restrict file access, time, disk, memory and concurrent work outside the reader. A separate process alone provides no such guarantee.
- [DuckDB's memory setting](https://duckdb.org/docs/stable/operations_manual/limits) only covers its buffer manager. Measure the whole process. Reject oversized image dimensions before decoding and treat Pillow's large image warning as a stop. Prove cleanup after an interruption on Windows and on the selected host.
- Validate provider responses and the browser contract. Generate browser types from the same field definitions. Follow [explicit types and snake_case](../../agent/coding_style.md), including local variables. Keep framework-required naming such as capitalized React component names at the boundary. Use [specific failures](../../agent/exceptions.md) and give users a safe next action.
- Keep sign-in and allowance changes on the server. Protect session cookies and require proof that changes came from the active application. A link visit, sign-in or retry cannot authorize a charge.

## Evidence and cost

Reviewed on 2026-12-31. The Windows workspace exposes Python 3.12.10, Node.js 24.19.0 and npm 11.17.0. Node meets the Vite guide's stated minimum. Django lists extended support for 5.2 through April 2028. Pick current compatible security patches at setup and plan an upgrade before support ends. The linked guides describe capabilities. This initial comparison preceded installation. B01 verified local behavior. B02 measured response sizes and timings on a few public examples. Hosting prices and performance under sustained load remain unverified.

Use the [first build checks](../../releases/01_inspection/build_plan.md) to measure usefulness, speed, bytes, peak memory, correctness and cleanup on the same records. For the local demonstration propose zero new service spend. Before hosting, price the smallest viable web service, any isolated reader, database, traffic, backups and logs using measured usage. Record a monthly ceiling and stop rule in the [cost review](../hosting/costs_and_limits.md). An invitation or a free user trial does not imply free hosting.
