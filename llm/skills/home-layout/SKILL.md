---
name: home-layout
description: Use before creating any folder in the home directory, saving a result outside a repository, writing tool output, preparing a file or page to open, keeping a large local copy, choosing an assistant workspace, filing, moving, renaming or deleting files or folders in this user's home (~/data, ~/scratch, ~/dev); deciding where a document, invoice, photo, screenshot, recording or project belongs; cleaning up a synced folder; taking a secret out of the cloud; or touching the sync pairs of ~/data (adding, removing, a "too many deletes" stop).
---

# Where things go in this home

Three roots: `~/data` is the data that matters and is synced to the cloud,
`~/dev` holds repositories, `~/scratch` is whatever may vanish tomorrow. Inside
`data` files are organised **by object** (a thing with a life that accumulates
papers), not by kind of document. Full description: `docs/target-layout.md` in
the `home-organization-template` repository.

Adapt the map and the commands below to the real tree before installing this
skill: an assistant follows it literally.

## Before writing from any project

- Recommend an existing class. Flag exceptions and ask before changing the layout or sync policy. Keep new files and folders out of the home root, the data root and domain roots. Add objects under existing classes.
- Put a large local collection in its object. Verify the precise sync exclusion or the absence of a covering pair before copying. Arrange another copy.
- Put a disposable page and its assets in `~/scratch/downloads/<object>`. Keep the original in its project.
- Start assistants outside `~/data`. Pass input paths explicitly. Redirect caches to `~/.cache/<tool>` and state to `~/.local/state/<tool>`. Keep deliverables in the project.
- Use `~/scratch/work/<job>` for output, `tools/<tool>` for disposable tool files, `tests/<bench>` for tests and `desktop` for desktop items. Keep the root clear. Review after 30 idle days. Leave open items and changes from the past 48 hours in place. Require approval of the deletion list.
- Keep secrets in a password manager. If required on disk use the system credential store or `~/.config/<tool>` with private permissions (700 directory, 600 files).

## Quick map (paths under `~/data`)

| What | Where |
|---|---|
| A document to file, destination not obvious | `inbox/00-review/<object>/` for manual review |
| Tax returns, payment receipts, income certificates | `personal/taxes/YYYY/`, all together; the year the document was issued or paid |
| Identity documents | `personal/identity/<document>/` |
| Bank, home, vehicle, phone and subscriptions | `personal/banks/<bank>/`, `homes/<home>/`, `vehicles/<vehicle>/`, `services/<provider>/` |
| Health, purchases with a warranty, trips | `personal/health/`, `purchases/<item>/`, `travel/<YYYY-MM-DD trip>/` |
| A story that crosses several objects (a theft, a move) | `personal/events/<YYYY-MM what>/` |
| A client: contract, invoices, expenses, projects | `work/<client>/{contract,invoices,expenses,projects}/` |
| Standards, catalogs, tools shared by all jobs | `work/reference/` |
| Phone photos | `media/photos/camera-roll/YYYY/YYYY-MM-DD_HH-MM-SS[_tag].ext` |
| Screenshots | `media/photos/screenshots/YYYY/YYYY-MM-DD_HH-MM-SS.png` |
| Exports from the RAW developer | `media/photos/albums/<YYYY-MM-DD Title>/` |
| RAW files with their sidecars | `media/photos/raw/<same album name>/` (local only, never inside `albums`) |
| Books, software, games, recipes | `library/{books,software,games,recipes}/<object>/` |
| Devices, network, servers | `technology/{devices,network,servers}/<object>/` |
| Finished project; live code | `archive/projects/<project>/`; `~/dev/<repo>/` |
| Drafts and text to paste elsewhere | `~/scratch/work/<job>/` |

Names: classes (first level under a domain) are English and lowercase; names
inside an object are free. Documents get the ISO date in front
(`2026-11-09 Tax payment receipt.pdf`). No `admin`, `misc` or `various` folders.

## Rules the folders do not tell

1. **`~/scratch` is never a parking place.** Moving the only copy of a file
   there is deleting it with a delay: scratch is disposable. A
   file leaving `data` has two outcomes only: a durable home, or a deletion
   called by its name and asked for.
2. Never print secrets. Recommend rotating any key exposed in cloud storage.
3. Inspect existing tool state before cleanup. Preserve attachments and settings. Ask before deleting anything.
4. Check the actual sync pairs. Within a pair a rename may count as a deletion. Across pairs expect a deletion and an upload.
5. **A "too many deletes" stop is the guard working.** Read the preview, check
   that every file exists at its new path, and let the user confirm. Never
   force a sync for them without having read the preview.
6. **Removing a pair:** print `id -> local folder` from the sync client's
   configuration, check the id twice, then remove. An id from memory removes
   the wrong pair.
7. **Dry run, apply, verify.** First the list of what moves, then the move,
   then the comparison of disk and cloud. Never overwrite: ask about duplicates and give different files distinct names.

## Thoughts to stop

| Thought | Reality |
|---|---|
| "I'll move it to scratch, so nothing is deleted" | It is a delayed deletion. Durable home, or a deletion said out loud. |
| "It is only a quarantine, we'll see later" | Nobody looks again: `scratch` gets emptied. |
| "I'll take it off the cloud into a hidden folder" | One copy is not "don't lose it": password manager. |
| "The sync stopped, force it" | Preview first: they may be real losses. |
| "I'll make a `misc` folder and sort it later" | It is a new object, or it stays in `inbox`. |

## Commands

```bash
python3 -IB scripts/media/reorder_roll.py  # preview before enabling the timer
scripts/home-check        # what is out of place, read-only
scripts/inbox-triage      # proposals for ~/data/inbox (--apply moves)
```
