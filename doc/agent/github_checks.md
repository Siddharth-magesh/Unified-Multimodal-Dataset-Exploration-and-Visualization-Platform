# GitHub checks

Each required check should name a failure that would justify blocking a merge. Explain who is affected and how to reproduce it. This guide describes future review rules. It does not request a workflow for the planning repository.

## Match evidence to the change

| Change | What would justify blocking it? | Evidence to request |
| --- | --- | --- |
| Planning only | Two documents promise incompatible behavior or leave a release decision hidden. | A reviewer follows the changed plan and links. No automated job is needed for prose alone. |
| Source support | The wrong revision opens, access is bypassed or a partial response looks complete. | Exercise an allowed, restricted and changed source example against expected results. |
| Analysis | Counts, denominators or units disagree between views. | Verify a small example with independently calculated answers. |
| User flow | A user cannot finish the task by keyboard or sees stale results. | Run the affected journey, including one failure and recovery. |
| Storage or permissions | Data remains accessible after expiry or crosses between users. | Demonstrate isolation, expiry and cleanup with invented records. |
| Deployment | A fresh installation cannot serve the intended workflow or a rollback loses data. | Start the proposed release in a safe environment, exercise the main task and rehearse recovery. |

## Rules for future automation

- Skip syntax-only, formatting-only, file-existence and import-only jobs. Keep editor conveniences local. A build by itself does not prove the product works.
- Run the relevant checks for affected behavior and shared dependencies. Require broader proof when a change affects many sources, stored data or access rules.
- Use stable local examples for routine checks. Separate provider availability and paid model trials from merge decisions. Keep live checks bounded and authorized.
- Report the case, expected result, observed result and reproduction steps without secrets. Use minimal permissions. Never expose credentials to untrusted changes.
- Investigate unreliable checks and name an owner. If a check is temporarily disabled, document the risk and alternate proof. Remove obsolete jobs and their required status entries together when authorized.

Before adding a required check, show a realistic change that it would reject and a valid change that it would allow.
