# Large project files

The project owner supplied a Windows shortcut named `Project MOSAIC.lnk`. Its target was confirmed to be a directory on the owner's machine. Keep machine-specific paths in the ignored `.mosaic.local.md` at the project root. Capacity, sharing permissions, synchronization, backups and permission to write specific material remain unverified.

A `.lnk` file is a shortcut. Do not append subfolders to its filename. On another machine locate the approved folder first. Keep the actual local path out of future application logic. This drive is a project resource. Production storage is a [separate decision](../../research/hosting/platforms.md).

## Proposed organization if large material is needed

| Relative location under the approved folder | Intended contents | Safeguard |
| --- | --- | --- |
| `source_material/<source>/<dataset_id>/<revision>/` | Permitted source files that cannot be reviewed through a smaller read | Record terms and acquisition date. Preserve the original edition. |
| `samples/<release>/<case_id>/` | Minimal approved examples for a trial | Avoid private records. Keep selection rules with the case. |
| `analysis/<release>/<case_id>/<run_id>/` | Reproducible measurements, summaries and charts | Record method and inputs. Separate runs so one cannot overwrite another. |
| `model_evaluations/<model_id>/<run_id>/` | Approved review evidence, resource measurements and aggregate error counts | No raw sensitive prompts or access keys. Check model terms. |
| `release_evidence/<release>/<review_id>/` | Approved large recordings or reports needed for a decision | Limit access, remove personal details and set expiry. |

The layout is a proposal. Create only the parts needed for approved material. Use safe, stable local IDs in paths. Keep the original source reference in the inventory. Avoid names taken directly from untrusted files.

## Before and after any transfer

- Confirm the destination, current user access, sharing settings, quota, local free space, expected size and sync behavior. Check [data rights](../rights_and_privacy.md). If unavailable, stop the transfer and report it. Never fall back to storing large files in Git.
- Assign an owner, purpose, expiry and removal plan. Keep the [inventory](retention.md) with the approved material. Share only safe references and conclusions in Markdown.
- Verify size, completeness and integrity after transfer. A synced deletion can propagate. Establish recovery separately and test it with disposable material before relying on it.
- Treat shared files as read-only inputs unless the owner assigns an editor. Give each run its own result location. Keep credentials in an approved secret store.
