# Where the product could run online

Start with the audience. A private review with a few invited users, a public website and a service that analyzes large media files can require different arrangements. These platforms are candidates. No account, region, price, free allowance or service limit is assumed.

## Options for an online trial

| Option and provider references | When to investigate | What to verify before relying on it |
| --- | --- | --- |
| One managed application on [Render](https://render.com/docs) or [Railway](https://docs.railway.com/) | A small team wants one place to run an initial web application. | Memory, processing time, idle behavior, persistent files, background work, region, backups and spending controls. |
| A web interface on [Vercel](https://vercel.com/docs) or [Cloudflare Pages](https://developers.cloudflare.com/pages/) with heavier work elsewhere | The browser interface and data service need separate release schedules or capacity. | Transfer and request limits, which service sees credentials, user access across hosts, preview visibility and combined cost. |
| Managed containers on [Google Cloud Run](https://cloud.google.com/run/docs), [Azure Container Apps](https://learn.microsoft.com/azure/container-apps/) or [Amazon ECS](https://docs.aws.amazon.com/ecs/) | Different workloads need separate resource limits or controlled scaling. A container packages a program with its runtime. | Setup burden, slow starts, simultaneous tasks, job cancellation, network costs, regional controls and maximum spend. |
| A managed virtual machine from a cloud provider | Work is steady and the team can maintain a server. | Security updates, monitoring, backups, failover, operational time and what happens during peak demand. |
| [Hugging Face Spaces](https://huggingface.co/docs/hub/spaces) or a specialist model host | A limited demonstration or an evaluated model needs specific hardware. | Visibility, sleeping behavior, storage, hardware charges, model terms and handling of inputs. |

## Compare the same online journey

Use the [first release cases](../../releases/01_inspection/acceptance.md). Ask what happens to the preview when a provider is slow, where temporary data lands, which logs see user input and what a cancelled request costs. Rehearse a failed release and a restore in an approved trial environment.

For each option, map the browser, application, source repository, storage and any model service. List the location, owner, data sent and deletion rules at every boundary. Keep the product independent of a developer's mapped drive.

## Decisions to make before deployment

- Choose public, invited or internal access. Define who grants and revokes it. Keep trial and production credentials, data and settings separate.
- Agree on geographic requirements, HTTPS for protected connections, a domain if needed, support contact, uptime expectations and how long a recovery may take.
- Choose only required storage and compute. Use the [cost worksheet](costs_and_limits.md). Check export and migration options before storing durable records.
- Decide who can deploy, stop or reverse a change. Follow the [operating guide](../../operations/running_a_release.md). Record the decision and evidence before creating resources.
