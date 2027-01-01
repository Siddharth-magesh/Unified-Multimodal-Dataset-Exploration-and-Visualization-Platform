# Working together

Use the same [work item](../coordination/templates/work_item.md) for a product discussion, a source investigation, a design review or a future engineering change. Record the outcome and evidence wherever the work already lives. A new document is useful only if the result has a lasting purpose.

## Divide responsibilities

| Responsibility | Decision or evidence to provide |
| --- | --- |
| Product owner | Chooses the user, task, release scope and what counts as success. Resolves tradeoffs. |
| Data reviewer | Checks source terms, meaning of fields, sample limits, calculations and how long data may be kept. |
| Experience reviewer | Follows the journey using a keyboard and a narrow screen. Checks that users can explain results and recover from errors. |
| Engineering owner | Explains how the change fits existing work, checks failure behavior and names a safe way to undo it. |
| Release owner | Collects evidence, names who will respond to failures and records the launch decision. |

One person can cover several responsibilities. Name actual people when work starts. An agent may investigate or draft for a role. It should identify whose decision is still needed.

## Work without overwriting one another

1. Read the active item and current changes. Agree on the outcome, the files each person owns, the information they must exchange and who will combine the work.
2. For shared changes, agree on a small example first. If two people are working on a chart and a count, settle whether missing values count toward the total before either changes the result.
3. Keep one editor for shared status and decision files during overlapping work. Send the editor the evidence and exact proposed update. Do not rewrite another person's edits or reset their branch.
4. Review the pieces together using the agreed example. If they disagree, preserve both findings and identify the smallest question that needs a decision.

## Hand over a stopping point

Report the work item, result, changed paths, evidence, limitations, unresolved choices and next action. If the work changed the plan, update the relevant page and the [queue](next_work.md). If it only answered a question, link the answer without creating another status file.

For example, “P03 found a source that lists split names but gives only a dataset total. The proposed screen can show that total above the selector. A reviewer still needs to confirm whether the preview terms allow displaying text.”
