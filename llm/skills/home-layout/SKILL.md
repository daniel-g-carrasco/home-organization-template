---
name: home-layout
description: Use when saving, filing, moving, renaming or deleting files or folders in this user's home (~/data, ~/scratch, ~/dev); deciding where a document, invoice, photo, screenshot, recording or project belongs; cleaning up a synced folder; taking a secret out of the cloud; or touching the sync pairs of ~/data (adding, removing, a "too many deletes" stop).
---

# Where things go in this home

Three roots: `~/data` is the data that matters and is synced to the cloud,
`~/dev` holds repositories, `~/scratch` is whatever may vanish tomorrow. Inside
`data` files are organised **by object** (a thing with a life that accumulates
papers), not by kind of document. Full description: `docs/target-layout.md` in
the `home-organization-template` repository.

Adapt the map and the commands below to the real tree before installing this
skill: an assistant follows it literally.

## Quick map (paths under `~/data`)

| What | Where |
|---|---|
| A document to file, destination not obvious | `inbox/` (the triage proposes; `inbox-triage` from a terminal) |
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
| Devices, network, servers | `technology/{devices,network,servers}/<object>/` |
| Finished project; live code | `archive/projects/<project>/`; `~/dev/<repo>/` |
| Downloads, drafts, text to paste elsewhere | `~/scratch/downloads/`, `~/scratch/` |

Names: classes (first level under a domain) are English and lowercase; names
inside an object are free. Documents get the ISO date in front
(`2026-11-09 Tax payment receipt.pdf`). No `admin`, `misc` or `various` folders.

## Rules the folders do not tell

1. **`~/scratch` is never a parking place.** Moving the only copy of a file
   there is deleting it with a delay: `scratch` gets emptied without a look. A
   file leaving `data` has two outcomes only: a durable home, or a deletion
   called by its name and asked for.
2. **No secrets in `data`**: everything there is uploaded. Keys, recovery
   codes and licenses go into the password manager (the user pastes them,
   never print them). A deleted file stays in the cloud trash for a while; a
   key that has been in the cloud counts as exposed, so offer to regenerate it.
3. **Application state and caches inside `data`** (`.claude`, `.codex`,
   `__pycache__`, `.ruff_cache`, office-suite profiles): they are rebuildable,
   so list them, delete them without asking and say so afterwards. Anything
   that may hold the user's own work (attachments, output files) stays where
   it is and you ask.
4. **Each domain under `~/data` is its own sync pair.** A move inside a pair is
   a move in the cloud too (with a client that tracks renames); a move between
   pairs is a delete plus an upload; renaming a domain means rebuilding the
   pair: ask first.
5. **A "too many deletes" stop is the guard working.** Read the preview, check
   that every file exists at its new path, and let the user confirm. Never
   force a sync for them without having read the preview.
6. **Removing a pair:** print `id -> local folder` from the sync client's
   configuration, check the id twice, then remove. An id from memory removes
   the wrong pair.
7. **Dry run, apply, verify.** First the list of what moves, then the move,
   then the comparison of disk and cloud. Never overwrite: an identical file
   already there is dropped, a different one gets ` (2)`.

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
scripts/home-check        # what is out of place, read-only
scripts/inbox-triage      # proposals for ~/data/inbox (--apply moves)
```
