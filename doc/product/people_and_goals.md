# People and the decisions they need to make

The [vision](../../README.md) names four audiences. The situations below are examples to validate with people who do this work. No user study has been run.

| Person | Situation | Decision the product should support | A misleading shortcut |
| --- | --- | --- | --- |
| Researcher | A paper points to a dataset with several editions. | Identify which version and split can reproduce the reported experiment. | Treating the latest files as the ones used in the paper. |
| Machine learning engineer | A team wants labeled examples in several languages. | Determine whether the fields, permissions and label coverage justify a training trial. | Treating a text field as a reliable language label. |
| Data scientist | Two catalogues list similar data in different units. | Decide whether to combine, compare or exclude them. | Matching fields by name alone. |
| Student | A course project needs a dataset that fits a laptop. | Find data with understandable examples, usable terms and a suitable size. | Confusing compressed download size with memory needed to work with the data. |

## One dataset, four perspectives

[Release 01](../releases/01_inspection/README.md) serves all four groups in one experience under [D08](../coordination/decisions.md). Imagine four people opening the same collection of support messages. Each would need different evidence from the first screen.

| User and decision | Useful first view | What might change their mind |
| --- | --- | --- |
| An engineer asks whether to try training a model. | Labels by split, counts of missing labels and examples behind each bar. | The category they want to predict is nearly absent from training. |
| A data scientist asks what needs cleaning. | Missing values by field, repeated examples and unusual values linked to rows. | The blank labels are confined to a test set where the publisher deliberately hides them. |
| A researcher asks whether they can repeat a study. | Edition, split sizes, field definitions and sample records. | The link now opens a different revision from the one in the paper. |
| A student asks what one example represents. | A labeled record alongside simple charts and plain explanations. | Several topics can apply to one message, so label counts can exceed the record count. |

## Starting points considered

Imagine the same person choosing data for a classifier that sorts customer requests.

| Starting point | What they need to do | Earliest useful result | Cost of making this first |
| --- | --- | --- | --- |
| They have a link. | Check the text, labels, split, language, restrictions and missing values. | Explain one reason to try it and one reason to be cautious. | They still need to find the candidate elsewhere. |
| They only know the task. | Find candidates, filter restrictions and inspect one. | Produce a short list with reasons. | Need search coverage, ranking and inspection together. |
| They already have two candidates. | Compare labels, units, size and quality on the same basis. | Choose one, or explain why the evidence is insufficient. | Need two reliable reads and rules for incompatible fields. |

The owner selected the first starting point in [D07](../coordination/decisions.md). The [roadmap](../releases/README.md) proposes separate releases for discovery and comparison.

## Learn before committing

Ask someone to show the last dataset they evaluated, without sharing restricted records. Capture the initial question, websites used, reasons they trusted a claim, time-consuming steps and what made them reject a candidate. Ask which missing fact would have changed the decision.

Write down observations separately from interpretations. Use anonymized notes and approved examples. Review contrasting cases such as a useful dataset with weak documentation and a well-documented dataset that fails the task.
