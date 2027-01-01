# Release 11 · Track changes over time

**Proposed outcome.** A team can see how a dataset changed, decide whether to revisit earlier results and tell when a check did not run. This builds on [identity and history](../../data/identity_and_history.md), comparisons from [03](../03_comparison/README.md) and explicit permission to retain a history.

## Milestones

1. **Choose what to follow.** Define who owns a watch, which source and selection it covers, how often checks are allowed and how to pause or end them. Agree on storage and cost.
2. **Preserve a baseline.** Record the edition, fields, collection method, profile definitions and time. Mark anything that cannot be repeated exactly.
3. **Detect meaningful change.** Separate description edits, new files, label changes, distribution shifts and changes in the analysis method. Check that both observations are comparable.
4. **Explain impact.** Let people inspect the two versions, affected fields and measurement limits. Flag experiments that may deserve review without claiming an effect on model accuracy.
5. **Control notices.** Offer a history first. For any approved notifications, agree recipients, thresholds, duplicate suppression, pause and unsubscribe behavior. Keep sensitive details out of notices.
6. **Operate over time.** Test missed checks, permission changes, interrupted runs, repeat processing, retention expiry and restoration. Measure delays, false alarms, missed changes and cost per watch.

## Release evidence

Replay a sequence with an unchanged version, a description edit, a new label, an outage and recovery. The outage stays visible as a gap. Retrying one observation does not create two changes. A different sampling method cannot silently become a data trend. Ending a watch stops future work and applies the agreed deletion policy.

## Limits and recovery

Make no promise of continuous coverage beyond the approved schedule. If a provider withdraws permission, stop reads and apply its retention requirements. If repeated failures or costs exceed limits, pause watches and show the last successful observation.
