"""Invented support requests. No access to a provider, user account or database."""

from datetime import date, timedelta

from .preview import attachment, message, preview, provider, split_name, topic

billing_questions: tuple[str, ...] = (
    "I was charged twice for my last order. Can you check the second payment?",
    "How do I update the card on my account?",
    "I cancelled my subscription last week but the renewal is still showing on my statement.",
    "Where can I download my invoice?",
    "The amount on my receipt is different from the total I approved at checkout.",
    "Can I get a refund for the unused portion of my annual plan?",
    "My discount disappeared.",
    "The app rejected my payment but my bank still shows a pending transaction. Should I try again?",
    "Could you add our company name and tax number to the invoice?",
    "I paid the full balance yesterday. Why does my account still say overdue?",
    "Is my credit transferable?",
    "How long does it take for the refund to reach the original card after you approve the return?",
    "I need a paper copy of my receipt.",
    "My payment link expired before I could complete checkout.",
    "Can I split the payment across two cards?",
    "The renewal price changed without warning. Can you explain which part of my plan changed?",
    "Please remove my saved card.",
)
delivery_questions: tuple[str, ...] = (
    "My package says delivered, but I haven't received it yet.",
    "Can I change the delivery address after placing an order?",
    "The tracking number hasn't updated in three days. Is the parcel still on its way?",
    "When will my order ship?",
    "The box arrived open and one of the items is missing.",
    "My parcel is at a pickup point across town. Can I collect it from a closer location instead?",
    "Could you leave the package at the front desk?",
    "I need the package before Friday. Is there still time to switch to express shipping?",
    "My order was returned to the warehouse even though the address was correct.",
    "How can I reschedule delivery?",
    "The courier called while I was at work. Will they make a second attempt tomorrow?",
    "Do you ship on weekends?",
    "Only one of two parcels arrived today. Could you send me the tracking link for the second one?",
    "The driver needs a gate code. Where can I leave instructions?",
)
contexts: tuple[str, ...] = (
    "",
    " I tried the help page first.",
    " A colleague contacted support about the same order last week, but we haven't received a reply.",
)
missing_topics: dict[int, tuple[str, str, list[attachment]]] = {
    3: ("A", "The total changed after checkout. I've attached both screens so you can see the difference.", [
        attachment(image="receipt", caption="Order summary before checkout"),
        attachment(image="payment", caption="Confirmation after payment"),
    ]),
    7: ("B", "I keep seeing this error when I try to open my account.", [
        attachment(image=None, caption="Account error on the sign-in screen"),
    ]),
    14: ("C", "Is this the right package? The label looks different.", [
        attachment(image="parcel", caption="Package at the front door"),
    ]),
    24: ("D", "Is anyone available to help?", []),
    38: ("E", "Could you reopen the case I submitted last month?", []),
    61: ("F", "I updated my details and now the app keeps taking me back to the same page.", []),
    85: ("G", "Please send the instructions again in English.", []),
}
other_images: dict[int, attachment] = {
    1: attachment(image="payment", caption="Payment confirmation for the last order"),
    2: attachment(image="parcel", caption="Delivery confirmation photo"),
    9: attachment(image="receipt", caption="Original order total"),
}


def question(items: tuple[str, ...], position: int) -> str:
    return items[position % len(items)] + contexts[position // len(items)]


def training_rows() -> list[message]:
    rows: list[message] = []
    billing_index: int = 0
    delivery_index: int = 0
    row_number: int
    for row_number in range(1, 101):
        request_id: str = f"{row_number:03}"
        label: topic | None = None
        text: str
        images: list[attachment] = [other_images[row_number]] if row_number in other_images else []
        if row_number in missing_topics:
            request_id, text, images = missing_topics[row_number]
        elif billing_index <= delivery_index or delivery_index == 42:
            label = "Billing"
            text = question(billing_questions, billing_index)
            billing_index += 1
        else:
            label = "Delivery"
            text = question(delivery_questions, delivery_index)
            delivery_index += 1
        day: date = date(2025, 4, 1) + timedelta(days=(row_number - 1) // 4)
        rows.append(message(
            request_id=request_id, submitted_on=day.isoformat(), text=text,
            topic=label, attachments=images,
        ))
    return rows


def test_rows() -> list[message]:
    questions: tuple[str, ...] = (
        "Can I move the appointment to a different day?",
        "The confirmation email arrived but the link leads to an empty page.",
        "Could you explain the new renewal options?",
        "Where do I enter a gift code?",
        "My delivery was postponed again. Please let me know what to expect.",
        "I returned both items. Why is only the first one listed?",
    )
    return [
        message(request_id=f"T{index:02}", submitted_on=f"2025-05-{index:02}",
                text=text, topic=None, attachments=[])
        for index, text in enumerate(questions, start=1)
    ]


def make_preview(source_url: str, source: provider, split: split_name | None) -> preview:
    rows: list[message] = []
    total: int | None = None
    if split == "training":
        rows = training_rows()
        total = 100_000
    elif split == "test":
        rows = test_rows()
        total = 10_000
    return preview(provider=source, source_url=source_url, split=split,
                   revision=4, publisher_total=total, rows=rows)
