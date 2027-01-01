# Exceptions and recovery

Handle an error where the caller can do something useful. If the current layer cannot recover, preserve the original cause and pass it to the layer that can. Keep private details out of the response.

| Situation | Expected handling | User action |
| --- | --- | --- |
| Unsupported link or type | Explain the supported input before work begins. | Correct the link or inspect available details. |
| Permission denied | Stop reading. Never try another identity or reuse a restricted preview. | Review access at the source. |
| Valid empty selection | Return an empty result with its scope. | Switch selection. |
| Some records cannot be read | Report accepted, rejected and unread counts where known. Suppress a result if skipping would mislead. | Inspect the limitation or choose a different part. |
| Source busy or temporarily unreachable | Honor its wait time. Retry only safe reads within a stated time and attempt limit. | Wait or retry without duplicate work. |
| Source revision changes midway | Discard incompatible partial results. | Reload one revision. |
| Cancellation or a size limit | Stop further work and clean up partial files. Distinguish cancellation from failure. | Choose a smaller scope or restart. |
| Unexpected defect | Stop the affected operation, return a safe reference and keep enough internal context to diagnose it. | Report the reference and retry only when safe. |

## Review the failure path

- Catch the specific failure you understand. A broad catch belongs at a final boundary that reports the failure safely and ensures cleanup. Never swallow an exception or replace it with a plausible zero.
- Use structured errors with a category, affected operation, safe explanation and whether retry is possible. Keep the original exception chain for authorized diagnosis.
- Release files, locks and connections even when work is cancelled. Commit a result only after its inputs and completeness are known. Repeating a request must not double count, charge twice or overwrite a good result with a partial one.
- Log an incident once at the responsible boundary. Include time, operation, safe reference and impact. Exclude source credentials, raw rows, signed links, private paths and prompts. Check nested errors for sensitive details too.
- When reviewing a change, walk through at least the most damaging plausible failure. Use [meaningful verification](testing.md) where a mistake would matter.
