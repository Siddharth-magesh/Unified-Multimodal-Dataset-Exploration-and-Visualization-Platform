# Tables and text

## Start with meaning

A table of messages might contain an ID, date, category, message and rating. Treat the ID as a reference even if it contains only digits. Review field descriptions, permitted values, units and how the source marks missing values.

| Question | First useful view | Deeper investigation when warranted |
| --- | --- | --- |
| What is present? | Field list, types, examples, counts and missing values | Patterns of fields missing together and repeated rows under a stated match rule |
| How are numbers spread? | Count, range, median and histogram showing counts by range | Quartiles, box plots, density curves and violin plots when enough observations support them |
| How balanced are labels? | Counts and percentages with a named denominator | Breakdown by split or language and review of rare labels |
| Do fields vary together? | Paired values and a scatter plot with units | Correlation table with paired counts and a warning that association does not establish cause |
| How long are documents? | Examples and lengths in a named unit such as characters | Word or token lengths with language rules and the exact method used to split text |
| Which topics appear? | Frequent terms with exclusions explained | Vocabulary, suggested language, topics, similar documents and grouped examples after [model review](../../research/ai/evaluation.md) |

## Review cases

- A value of zero is a valid rating in one source and means “unanswered” in another. Display the definition before combining counts.
- One record has three labels. Counts of assigned labels may exceed the record count. State whether percentages refer to assignments or records.
- A long message is shortened on screen. Compute length from the approved original and state if the read itself was truncated.
- One document contains several scripts. Keep original text intact. Mark detected language as an estimate and allow an unknown result.
- For extreme values, explain the rule used to flag them and let the person inspect the original. Keep them in the data unless a visible filter excludes them.

For a chart that compresses many fields into two dimensions, explain which inputs and method were used, what information is lost and why nearby points are worth inspecting. Similar positioning alone cannot establish a real class.
