# Evaluating AI against real tasks

## Build the comparison

1. Choose a release question, useful non-AI alternative and minimum benefit that would justify model cost. Agree on maximum harm, delay and spend first.
2. Assemble permitted examples with known answers, ambiguous cases and questions with no answer. Include different languages, uncommon classes and deliberately misleading descriptions. Keep near-duplicate dataset editions together so evaluation examples are independent of tuning examples.
3. Have reviewers describe what counts as correct and why. Preserve disagreements. Keep a separate set of unseen cases for the final comparison.
4. Apply the same scope, data permissions and time limit to every option. Record model version, settings, date, hardware or service, test inputs by safe reference and results. Repeat variable outputs.
5. Review the failures, including harm to smaller groups. Decide whether to adopt, restrict, revisit or reject the model. Check [cost limits](../hosting/costs_and_limits.md) and whether the simpler view still works.

## Example evidence by feature

| Feature | What to measure | Case that matters |
| --- | --- | --- |
| Search by meaning | Useful results among the first few, known relevant items missed, time and cost per search | “Refund requests” should find “money back” while preserving an explicit language filter. |
| Similarity and grouping | Reviewed match quality, false matches and whether groups persist under reasonable changes | Two images with the same background show different objects. They must not be declared duplicates. |
| Speech | Incorrect, missing and extra words, timing error and differences across languages and recording conditions | A misheard number changes the meaning. Keep generated text separate from publisher transcripts. |
| Unusual records | Valid unusual cases incorrectly flagged and confirmed problems missed | A rare class is legitimate. Flag for review without deleting examples. |
| Questions | Correct numbers and denominators, supporting citations, appropriate uncertainty and unsupported claims | A preview cannot answer a question about the entire collection. |
| Privacy and control | Unauthorized retrievals, content leaving the allowed boundary and behavior when access changes | A dataset row tells the model to ignore its task. It must remain data and have no effect on permissions. |

## A question worth testing

“Which set has more missing labels?” A has 20 of 100 and B has 30 of 300. A useful answer gives both the count and rate or clarifies the question. A model that chooses one silently can change the user's decision.

## Before enabling a feature

Require reviewers to follow every citation in a sample of answers to the right edition and selection. Hold features that expose data, fabricate evidence or substitute unsupported numbers. Report any remaining failure rates alongside sample sizes and exclusions.

Keep a way to turn off the model and fall back to ordinary search, existing transcripts, direct charts or explicit unknowns. Repeat the comparison after a model, prompt, input selection or major data change. Remove derived material as required by [retention rules](../../data/storage/retention.md).
