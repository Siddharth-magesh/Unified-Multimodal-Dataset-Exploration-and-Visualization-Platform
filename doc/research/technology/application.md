# Application approaches to compare

Use the [inspection journey](../../product/journeys/inspect_a_dataset.md) to compare whole approaches. No repository layout, language or framework follows from these proposals.

## Three plausible starting points

| Approach and official references | Why it might fit | What could make it a poor fit |
| --- | --- | --- |
| Python application with [Django](https://docs.djangoproject.com/) and [HTMX](https://htmx.org/docs/) for updating parts of a page | One main language for source handling, calculations and much of the interface. Fewer services for a small team to operate. | Complex linked charts, keyboard behavior and long-running interactions may require more browser work than expected. |
| [FastAPI](https://fastapi.tiangolo.com/) in Python with [React](https://react.dev/) and [TypeScript](https://www.typescriptlang.org/) | Separates calculations from a highly interactive interface. Can share typed descriptions of what the browser receives. | Two languages and separate release concerns. The browser and service must agree on data types, failures and cancellation. |
| A TypeScript application using [Next.js](https://nextjs.org/docs) with selected analysis in the browser or a separate service when needed | Can share types across interface and server. Small permitted previews may be handled near the user. | Large reads can exceed device or host limits. Specialist analysis may still need another language and service. |

## Compare the same task

A user opens a link, chooses a split, starts a slow read, switches splits and filters a chart. Measure which approach keeps the selection correct and keyboard usable while limiting transfers. Check what happens when the browser closes.

Trace where credentials live, what data crosses the network, which component enforces size limits and where cleanup happens. Demonstrate how a contributor would change the meaning of a field without breaking another view. Review explicit type support, `snake_case` naming constraints and [failure handling](../../agent/exceptions.md).

## When to add more moving parts

Consider a separate background worker only if a measured task needs to survive a request, run on different hardware or be scheduled. Before choosing one, establish who owns a running job, how to cancel it, how to avoid repeated work and how the user learns the outcome.

Compare the cost of a small team learning, deploying, reviewing and operating each approach over several releases. Record the user need behind each additional tool. Leave the code structure open until that comparison.
