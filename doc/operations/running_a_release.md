# Running a release

Plan how a release will be supported while choosing its scope. Start with the smallest environment that serves the agreed audience and permits a safe recovery. Confirm responsibilities before anyone relies on the product.

## Before a trial

1. Name the release owner, support contact, data reviewer and person who can stop access. Define the intended audience and what happens when someone leaves.
2. Record which version is being reviewed, how it differs from the last working version, which sources are enabled and what data may persist. Keep trial material separate from live user data.
3. Use protected connections, limited service permissions and a separate place for secrets. Rehearse revocation and rotation. Check that diagnostic messages contain no sensitive input.
4. Choose [cost and resource limits](../research/hosting/costs_and_limits.md), response expectations, acceptable data loss and recovery time. Record actual targets before relying on them.
5. Rehearse restoration using approved disposable material. Check previous versions can read retained records or plan a safe conversion. Document irreversible changes before authorizing any rollout.
6. Run the main journey and the most damaging failure case in the intended environment. Include stale results, cancellation, loss of access, an unavailable provider and a slow device where relevant.

## Watch what users experience

| Signal | What to record safely | What should prompt action |
| --- | --- | --- |
| Ability to finish | Completed, blocked, cancelled and failed tasks by operation and source | A previously reliable task starts failing or users cannot interpret the result. |
| Speed and load | Time to useful preview, slow cases, pending work, memory and transferred bytes | Slow users or one large request consume the agreed capacity. |
| Integrity | Revision changes, missing fields, rejected records and inconsistent totals | A chart may describe the wrong selection. |
| Privacy | Access denials, failed removals and unexpected transfers, using safe references | A protected record may be visible or retained improperly. |
| Cost | Usage and estimated spending by source, feature and environment | A warning or stop threshold is reached. |

Define the owner, threshold and response for each warning. Avoid collecting source links, raw records, user questions or credentials just to count errors. Distinguish expected access denial from an outage.

## Launch and follow-up

Use the [release review](../coordination/templates/release_review.md). If approved, begin with the agreed audience and verify a complete journey after launch. Watch for regressions in earlier releases. For unsafe results, follow the [incident process](incidents.md).

Review usage, unresolved mistakes, support requests, spending, stored data and recovery readiness at the agreed follow-up. Update the release evidence and the [current phase](../agent/current_phase.md). Assign ownership to remaining risks before expanding access.
