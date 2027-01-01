# How the views fit together

Start with the decision, identify the unit being counted and offer a view that answers it. A file extension alone cannot tell us what one record means. A table can contain dates, free text, image references and labels in the same row.

| Question | Proposed view guide | First planned release |
| --- | --- | --- |
| Which fields and labels look usable? | [Tables and text](views/tables_and_text.md) | [01](../releases/01_inspection/README.md) |
| Which images, captions and fields belong to this record? | [Images and paired records](views/images_and_pairs.md) | [01](../releases/01_inspection/README.md) |
| Are two groups comparable? | [Comparison rules](comparisons.md) | [03](../releases/03_comparison/README.md) |
| Do the marked regions match the objects in the picture? | [Image annotations](views/images_and_pairs.md) | [04](../releases/04_images/README.md) |
| Does the transcript match the recording? | [Audio and video](views/audio_and_video.md) | [05](../releases/05_media/README.md) |
| Where and when are observations missing? | [Time series and maps](views/time_and_maps.md) | [06](../releases/06_time_and_place/README.md) |
| Which connections or shapes are present? | [Graphs and 3D](views/graphs_and_3d.md) | [07](../releases/07_graphs_and_3d/README.md) |
| Which work used this edition? | [Relationship evidence](relationships.md) | [08](../releases/08_relationships/README.md) |

## Shared behavior

1. Inspect the publisher's field descriptions and permitted examples. Preserve the original type alongside any suggested interpretation. Ask for clarification when a field such as `20240201` could be an ID or a date.
2. Choose the simplest useful view. State what one mark, row or count represents. Explain missing, unreadable and excluded values using the [sampling rules](../data/sampling.md).
3. Show the selected version, filters, units and observed counts. Keep related views aligned by record identity. Distinguish an unlinked part from an empty one.
4. Preserve a readable alternative to every visual. Offer a reset and an explanation of why a view cannot be shown safely.
5. Verify a small known case by hand and a difficult case at the intended limit. Add a new data type only after deciding its safe preview, useful measures, comparison rules, fallback, costs and review examples.

These guides describe possible analyses over the life of the product. The release scope determines which ones actually ship.
