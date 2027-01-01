# How to tell whether a release helps

Start with a real decision. Observe someone doing the task with their current tools, then with MOSAIC on a comparable example. Vary the order across people to reduce learning effects. Ask them to explain the conclusion before offering hints.

## Evidence for review

| Question | How to measure it | What could hide a problem |
| --- | --- | --- |
| Did people reach a supported decision? | Count correct unassisted decisions out of all attempts. Accept a justified “insufficient evidence”. | Counting every completed page view as success. |
| Did they understand scope? | Ask which source, split and records a number describes. Record each incorrect interpretation. | Giving the answer in the prompt. |
| Did the product save effort? | Compare time to a justified decision, number of external lookups and points of confusion. Include failures separately. | Looking only at people who finished. |
| Can they recover? | Give a blocked or oversized example. Observe whether they can explain it and choose a safe next step. | Ignoring people who abandon the attempt. |
| Are results correct? | Compare counts, labels, units and links against known examples and independent calculations. | Checking two charts that use the same wrong calculation. |
| Is it practical to run? | Record bytes read, peak memory, time to first useful result, slow cases, failure rate and cost per completed task. | Hiding the cost of failed or repeated work. |
| Does it work for different users? | Repeat the main task by keyboard, with assistive tools and on small screens. Record blockers separately. | Averaging access failures into a general score. |

## Set targets before the trial

In P04 and P05 choose audience, example sets, number of attempts and thresholds for speed, cost, task success and user understanding. Record why each target is useful. Compare common cases with large, slow or restricted ones. Keep exact counts when the group is small.

Treat a wrong revision, a private data leak or a false claim of complete coverage as a reason to hold the affected feature. Fix the case and repeat it. For other shortfalls, document user impact and who accepts the risk.

Keep only approved, minimal observations. A fictional example shows how to report findings without storing anyone's records. “3 of 5 readers confused preview size with training size.”
