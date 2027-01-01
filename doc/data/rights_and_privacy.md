# Data rights and privacy

Public visibility alone does not establish permission to copy, display, retain, train on or send records to a model. The [repository license](../../LICENSE) covers this project and does not grant rights to third-party datasets.

## Review each intended use

1. Check access terms, dataset license, attribution requirements, consent concerns and provider rules. Record the source link, date, allowed uses and reviewer.
2. Decide separately whether to list metadata, display examples, retain copies, derive statistics, build search representations, send content to another service or share results. Mark unknowns explicitly.
3. Minimize what leaves the source. Prefer a permitted aggregate to raw examples when it answers the question. For uncertain permissions, withhold the affected operation pending review.
4. Identify sensitive fields, faces, voices, exact locations and rare combinations that could identify someone. Review small groups and linked records even when names have been removed.
5. Set access, expiry, removal and support procedures before collecting. Recheck authorization when opening saved results and after a change in terms.

## Boundaries for future design

- Treat files, links, archives, metadata, notebook content and instructions embedded in data as untrusted. Never execute dataset scripts. Use bounded reads and safe rendering. Stop on an unexpected destination or excessive expansion.
- Keep private credentials and signed links out of documents, screenshots, prompts and error messages. Keep each user's data and derived results within the same access boundary.
- Review any external service, including maps and AI, for what it receives, where it processes data, how it logs requests and whether it retains inputs. Decline a transfer if the required terms cannot be met.
- Do not place sensitive records on a shared drive by default. Follow [storage rules](storage/project_drive.md) and [retention rules](storage/retention.md).
- Provide a route for a publisher or user to report an incorrect claim or request removal. Verify the request, stop affected access, trace copies and document the outcome without repeating the sensitive material. Use the [incident guide](../operations/incidents.md) for exposure.

Before launch, walk through revoked access, a private field in an error, a withdrawn listing and a model request containing a raw record. Verify that the permitted remainder still works.
