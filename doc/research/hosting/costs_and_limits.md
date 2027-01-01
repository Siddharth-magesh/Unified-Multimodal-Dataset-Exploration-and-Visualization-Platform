# Cost and resource planning

Set limits for a user task and for the whole service. Record currency, region, price source, date, billing units, assumptions and a named budget owner. No spending amount or provider has been approved.

## Estimate three workloads

| Scenario | What to estimate | What to watch |
| --- | --- | --- |
| Invited trial | Number of reviewers, sessions, previews and repeated reads | Whether fixed monthly fees exceed the value of a small trial |
| Typical use | Daily users, tasks per user, bytes per task, compute time, stored results and model calls | Cost per useful decision, including failures and repeated work |
| Busy or abusive period | Simultaneous large reads, slow sources, retries, model demand and repeated searches | Maximum exposure before limits stop additional work |

## Monthly worksheet

- **Reading and transfer.** Multiply attempted reads by average bytes per read for each network leg. Include retries and any paid provider requests. Price incoming and outgoing traffic separately where the provider distinguishes them.
- **Processing.** Count running time, memory and specialist hardware using the vendor's billing units. Include idle capacity, startup and cancelled work.
- **Storage.** Estimate average retained size across raw copies, summaries, search data, backups and logs. Multiply by the applicable monthly rates. Include read and write charges.
- **AI.** Estimate input and output volume, embedding refreshes, transcription minutes and hardware time. Avoid counting the same hosted work twice.
- **Total.** Add base fees, database, monitoring, support and recovery costs. Divide by completed useful tasks for a comparable unit cost. If none complete, report the loss directly.

**Illustration only.** Twenty reviewers opening five previews a day for ten days means 1,000 previews. At 8 MB per preview that is 8 GB using decimal units. If 100 previews repeat once at full size, the same network leg carries 8.8 GB. The actual source read may be much larger than the displayed preview.

## Decide limits and responses

| Boundary | What to set | Behavior when reached |
| --- | --- | --- |
| A single operation | Elapsed time, bytes, rows, decoded size, memory and allowed retries | Stop safely. Explain which limit applied and whether a smaller selection is possible. |
| A person or source | Concurrent tasks, requests over time and allowed provider usage | Wait or decline extra work. Preserve existing results and honor provider limits. |
| A release or month | Spending warning, stop threshold, owner and review interval | Warn the owner, pause optional high-cost work and preserve low-cost source information where possible. |
| Scheduled work | Check frequency, retry ceiling and maximum historical storage | Pause overdue or unaffordable watches. Record gaps explicitly. |

Verify enforcement independently of billing emails, which may arrive late. Include a rehearsal where an operation exceeds a limit and a user cancels another. Check that work stops and the result is labeled correctly.
