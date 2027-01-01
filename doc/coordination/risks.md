# Risks to review before each release

These are plausible risks. Assign people and severity when a release is agreed. Review new evidence during planning, before launch and when an incident changes the assessment.

| Risk and where it starts | Early warning | Prevention and proof | Response owner and first action |
| --- | --- | --- | --- |
| Misleading sample, R01 | A user repeats a preview percentage as a population fact. | Run the [ordered example](../releases/01_inspection/acceptance.md) and ask them to explain it. | Product owner revises the claim or hides the statistic. |
| Data exposure, R01 | Samples appear in logs, shared files or an expired view. | Check source rights, separation and removal with invented records. | Release owner stops access and follows the [incident guide](../operations/incidents.md). |
| Changing source, R01 | A revision changes while reading or a field disappears. | Record revision and time, handle partial results, exercise one changed response. | Data reviewer pauses the affected view and rechecks its meaning. |
| Runaway cost, R01 onward | Bytes read, repeated work or model spend grows faster than users. | Agree on [limits](../research/hosting/costs_and_limits.md), measure worst cases and rehearse stopping work. | Operations owner stops expensive work first. |
| False equivalence, R03 | Different units, populations or labels appear directly comparable. | Require visible mappings and an incompatible example. | Data reviewer removes the affected comparison. |
| Broken pairing, R01 onward | A missing file shifts a caption onto the wrong image. | Check [record and image links](../releases/01_inspection/acceptance.md) after filtering, missing files and late responses. | Engineering owner disables the paired view and audits previous outputs. |
| Weak attribution, R08 onward | A mention becomes a claim of training or a model invents a source. | Trace each claim to a specific passage or computed result. | Research reviewer withdraws unsupported claims and rechecks similar ones. |
| Missed monitoring, R11 | A failed check appears as “unchanged”. | Simulate a failure and recovery over several checks. | Operations owner marks the gap and pauses unreliable notices. |
| Team drift, all releases | Two pages disagree on a decision or two contributors edit shared state. | Assign one editor, link the authoritative page and review handoffs. | Product owner resolves the decision and updates the affected plans. |
