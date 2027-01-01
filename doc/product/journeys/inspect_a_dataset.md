# Inspect a known dataset

**Proposed journey.** A researcher wants public examples of support messages labeled by topic. They have a link but do not know whether the labels are usable. “Support Topics” is an invented dataset for planning.

| Step | What the user sees or does | What they should learn |
| --- | --- | --- |
| 1. Open | Paste the original link into MOSAIC or use the [URL prefix](dataset_links.md). See the publisher, source, description, version and original page. | “This is the dataset I meant.” |
| 2. Check terms | See the source's access conditions and license link. Missing details say “Terms unknown”. | “I still need to check reuse rights.” |
| 3. Identify the selection | Use the English training split if the link names it. If the link leaves multiple choices, select English and training. See message, topic and optional screenshots. | “These labels belong to training examples.” |
| 4. Preview | The sample and topic chart load automatically within limits. In this example, 100 rows arrive. See the selection method next to the count. | “These examples appear to be sorted by date.” |
| 5. Inspect | Open the topic breakdown and select missing values. The same seven rows appear in the table. | “Seven of these 100 lack a topic. I do not know how often this happens elsewhere.” |
| 6. Follow a link | Open a request with two screenshots and read each supplied caption. Return to the seven filtered rows. | “Two images belong to one request. The topic label applies to the request.” |
| 7. Switch | Choose the test split. Its labels are withheld. Previous rows and counts disappear. | “Unavailable labels are different from missing ones.” |
| 8. Decide | Return to the source with the dataset reference, version, evidence and uncertainty. | “I can investigate training labels. I still need evaluation instructions.” |

The [preview rule](../experience/page_behavior.md) applies equally to pasted and prefixed links. The 100 rows illustrate one possible result. The actual number can vary with the source, selection and limits.

## Request a larger sample

After step 5, a guest can continue inspecting the seven rows. Choosing **Analyze more** explains the [free invited trial](../subscriptions.md). Declining sign-in keeps the same seven rows visible. An invited reader can sign in to MOSAIC and confirm a larger sample of up to 1,000 records. Replace the previous counts with counts for the actual new sample. Explain how the rows were selected. Signing in never unlocks restricted provider data.

## When the dataset contains only one kind of data

A table can open on its rows and fields. A collection of documents can open on readable excerpts and their lengths. An image collection can open on a gallery even if the publisher supplied no text. Keep the source, selection and preview limits visible in every case.

## If access ends at the public description

At step 2, suppose the researcher sees the publisher’s description but the training files require approval. Keep the permitted description and offer a link to the original provider instead of continuing to the preview.

> The publisher requires approval to read these files. Visit the dataset page to review the access instructions. MOSAIC can only preview public files that open without signing in.

If only one linked screenshot requires sign-in, keep its place beside the permitted message. Mark it as restricted. The message still counts toward the selected rows. The screenshot contributes no measurements to the image summary.

## What survives an interruption

- If a screenshot fails, show what happened on that request. Keep permitted text and captions attached to their original records. See the [seven-request example](../../releases/01_inspection/acceptance.md).
- If metadata loads but records fail, keep the source details and show why the preview stopped. Do not invent a row count.
- If the user changes selection during a slow read, only results for the new selection may appear. A late response for the old split must be ignored.
- If no fixed version is available, give the observation time and explain that repeating the request can yield different data.
- If a file is too large, tell the user which limit applied. Offer a smaller permitted selection, a source link or cancellation.

## What the user can take away

> I inspected Support Topics, English, training, revision 4. The publisher reports 100,000 training rows. Seven of the first 100 rows had no topic. The preview was ordered by date. I still need to check later rows and the reuse terms.

Keep these details visible while the reader explores. Discard the preview and filters at the end of use. A MOSAIC account does not save a history of datasets.
