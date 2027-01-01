# Images and paired records

## What counts as one example?

Record A has two images and three captions. Record B has one image and no caption. A record-level summary has two records, an image summary has three images and a caption summary has three captions. The source must say whether each caption describes the whole record or a specific image.

- Preserve the source's explicit links. Never pair separate lists by position unless the source defines and validates that ordering.
- Show missing or unreadable parts in their original record. Count broken links separately from records that are legitimately text-only.
- Keep a caption, transcript, label, region or timestamp attached to its intended part when sorting, filtering and changing the visible size.

## What the preview can establish

A provider may return a square thumbnail for a landscape photograph. Label the size of the preview separately. Use verified source dimensions for a chart of original sizes. If only the thumbnail is available, count the original dimensions as unknown.

For [Release 01](../../releases/01_inspection/README.md), the proposed views include a gallery, linked records, known image properties and counts with clear units. [Release 04](../../releases/04_images/README.md) proposes deeper inspection of annotations and comparisons. Similarity search has its own [evaluation](../../research/ai/evaluation.md).

## Useful views

| View | What the reader can inspect | What to verify |
| --- | --- | --- |
| Gallery | Representative or selected examples, captions and class labels | Explain selection. Respect display restrictions and hide sensitive material where required. |
| Image properties | Width, height, aspect ratio, file type and size | Explain orientation, unsupported formats and discrepancies between file size and decoded memory. |
| Annotations | Boxes, masks or marked points over the original image | Verify coordinate units, origin, orientation and scale. Flag invalid bounds. |
| Label and pairing counts | Class balance, missing captions and number of objects per image | Name the unit of count and account for multiple labels. |
| Similar examples | Nearby items under an evaluated model | Show which model and input produced the suggestion. Review examples visually before drawing conclusions. |

## Cases that should change the design

A portrait file displays sideways until its recorded orientation is applied. The annotation must undergo the same transformation. If its coordinate system is unknown, withhold the overlay.

A thumbnail loads but access to the original has expired. Recheck whether display of the thumbnail is still permitted. Keep a text description available when authorized. Use the [shared accessibility rules](../../product/experience/page_behavior.md).
