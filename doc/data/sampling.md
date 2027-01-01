# Sampling and truthful counts

A sample lets someone inspect a large collection within a limit. Choose a method for the decision and explain its blind spots. Keep a record of what the source reported, what was read, what could be analyzed and what is currently displayed.

| Method | Useful for | What can go wrong |
| --- | --- | --- |
| First available records | Fast inspection of layout, types and examples | Ordered files can hide classes, later years or other languages. |
| Random selection with a repeatable rule | Estimating a distribution when each eligible record has a known chance of selection | A provider may expose only a subset. Repeating the same rule on different files can change the result. |
| Deliberate examples from each group | Reviewing rare categories, speakers or regions | Equal numbers from unequal groups distort overall proportions. |
| Time window or geographic region | Investigating one interval or area | Patterns elsewhere can differ. |
| Every eligible record | Exact counts for one well-defined selection | Missing files, rejected rows or a partial read can invalidate the claim of completeness. |

## Explain the denominator

Suppose a source lists 10,000 rows. A read attempts 200, four cannot be parsed, 196 are evaluated and 12 of those lack a label. The screen displays the first 20 accepted examples.

- Say “12 of 196 evaluated rows lack a label. Four attempted rows could not be read.”
- Explain that 20 examples are currently visible and that 10,000 is the publisher's count.
- Do not silently treat rejected rows as missing labels, or divide 12 by the visible 20, attempted 200 or reported 10,000.

A field can be absent, explicitly empty, marked unavailable by the source or contain a valid zero. Define what counts as missing for that field. Explain any use of special values such as `-1`. Keep “unknown”, “withheld” and “not applicable” distinct where possible.

## Before publishing an estimate

Identify the population, unit of selection, eligibility rule, order, selection method and exclusions. Record how to reproduce the selection where possible. Use an uncertainty range only if the method supports one. When selection bias is unknown, describe the observed records directly.

Stop at approved limits even if the source reports a larger total. A transfer limit governs bytes read. A display limit governs what the person sees. Record both if they differ.
