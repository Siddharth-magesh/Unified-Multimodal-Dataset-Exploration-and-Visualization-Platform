# From a proposal to a release

A phase delivers one complete product outcome to a named audience. A milestone proves part of it. A work item answers one question or makes one reviewable change. A session may end in the middle of any item.

For instance, within the proposed inspection release, showing a sample is one milestone. Establishing what “first 100” means for an ordered split is one work item. Finishing that investigation leaves the rest of the release open.

## How work advances

| Stage | Work to do across sessions | Evidence needed to move on |
| --- | --- | --- |
| Understand | Observe a real task. Ask where users lose time or make mistakes. Check data permissions and alternatives. | An example, intended user, desired decision, limits and a reason to prioritize it. |
| Define | Walk through success, partial results, failure and recovery. Decide what belongs later. | Reviewed release scope, measurable targets, dependencies and explicit exclusions. |
| Investigate | Compare viable approaches using the same cases. Price likely usage and identify how to stop safely. | A decision with evidence, remaining uncertainties and named owners. |
| Deliver | After implementation is requested, divide each milestone into reviewable work. Integrate completed parts regularly. | A user can demonstrate each result and its most important failure case. |
| Try with users | Run the whole journey with the intended audience. Observe interpretation, performance, cost, accessibility and failures. | Actual results against the agreed targets. Explain any shortfall and its consequence. |
| Release | Name who can launch, pause or restore service. Verify data rights and support instructions. | [Release review](templates/release_review.md) records the decision, evidence and recovery method. |
| Follow up | Check real outcomes after launch. Fix harm, remove temporary data and review unresolved risks. | Note what shipped, who received it, what went wrong and which items carry forward. |

Stages can overlap. If a later finding undermines the scope, revisit the decision. Record a material scope change before adding work. Keep previous releases usable as later capabilities arrive.

## Keeping a shared record

- Keep each release's promise and milestones in its release folder. Add detailed work items only when their scope is clear. Give each an owner, a status, dependencies and evidence using the [work item format](templates/work_item.md).
- Use proposed, agreed, in progress, blocked, in review and complete for work items. A blocked item names the decision or dependency needed. Complete means its evidence has been reviewed.
- Store concise, safe conclusions in Git. Point to restricted evidence using an approved reference. Recheck access and retention before keeping any example.
- Use [current phase](../agent/current_phase.md) for today's status and [next work](../agent/next_work.md) for actionable work. Do not advance a phase when only a single milestone passed.
