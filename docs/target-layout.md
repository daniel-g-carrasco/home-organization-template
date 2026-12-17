# Target Layout

## Three Roots

```text
~/data/      valuable personal, professional, media, and reference files
~/dev/       source repositories and development workspaces
~/scratch/   temporary, generated, rebuildable, or disposable work
```

`~/scratch` is disposable by contract, so it is never a parking place: moving
the only copy of a file there is deleting it with a delay. A file that leaves
`data` either gets a durable home or is deleted on purpose.

## Domains

The first level of `~/data` is a short, stable list of domains:

```text
inbox  personal  work  community  technology  library  media  shared  templates  archive
```

If `data` is synced to a cloud, each domain (or a few large subfolders of one)
is usually its own sync pair. That makes domains expensive to rename and cheap
to fill: add objects inside them, do not invent new domains.

There is no `data/projects`. Code lives in `~/dev`; finished side projects and
their releases go to `data/archive/projects`.

## Object Rules

Inside a domain, files are organised by object, not by kind of document.

1. An **object** is a thing with a life that accumulates papers: a car, a bank
   account, a home, a phone line, a client, a professional title, a purchase
   with a warranty. One folder per object.
2. Inside an object files stay flat, named with an ISO date first when they
   have one. Add a subfolder only above 15-20 files or for a clear phase
   (`drafts` / `final`).
3. **Taxes are by year** (`personal/taxes/2025/`), using the year of the
   document: a return filed in 2021 goes in `2021`. Payment receipts, income
   statements, returns, social-security contributions, and the year's
   deductible expenses live together, the way an accountant asks for them.
4. **Events** collect what crosses several objects: `events/2024-05 lost wallet`
   holds the police report and the requests for duplicate cards.
5. No `admin`, `misc`, `other`, `documents`. A file without an obvious home is
   either a new object or stays in `inbox`.
6. Classes (the first level under a domain) are English and lowercase. Names
   inside objects are free, in whatever language makes them readable, spaces
   included.
7. Numbers only where order is real, such as the phases of a project
   (`10-inputs` ... `50-deliverables`).

## Example Tree

```text
~/data/
  inbox/              intake only; 00-review/ for things waiting for a decision
  personal/
    identity/         id-card/, passport/, driving-licence/, tax-code/, older cards
    taxes/            2024/, 2025/, 2026/
    profession/       degree/, professional-order/, courses/
    freelance/        business registration, social security, digital signature
    jobs/             cv/, one folder per past employer
    banks/            main-bank/, savings-bank/
    homes/            main-home/ (with residence/), parents-home/
    vehicles/         family-car/
    services/         mobile-line/, public-transport/, museum-pass/
    health/           one folder per medical specialty, family doctor, prescriptions/<year>/, fitness/
    purchases/        one folder per purchase with receipt and warranty
    events/           dated folders for things that cross objects
    travel/           one folder per trip (tickets, bookings)
    family/
    call-recordings/  YYYY/YYYY-MM-DD_HH-MM-SS_<contact>[_in|_out].ext
  work/               see "Work" below
  community/          one folder per association or group
  technology/         devices/ network/ servers/ services/ security/ reference/ archive/
  library/            books/ fonts/ games/ software/ travel/ recipes/
  media/
    photos/           camera-roll/YYYY/, raw/, albums/, screenshots/, 00-review/
    audio/            music/ (other people's albums), music-projects/ (own work)
    video/            movies/, screencasts/, projects/ (editing projects)
    recordings/       audio and voice recordings, by year
  shared/             one dated folder per share
  templates/
  archive/            personal/, work/, education/, projects/ (finished side projects)

~/dev/                source repositories

~/scratch/
  downloads/
  desktop/
  work/
  tests/
  tools/
    mobile/
    media-cache/
```

`scripts/bootstrap-layout` creates the domains and classes only. Objects (a
bank, a car, a tax year) are created when their first paper arrives, never as
empty placeholders.

## Photos And The Cloud

RAW files are large; their exports are small. A sensible split: sync
`camera-roll` and `albums` (exports), keep `raw` local only with its own backup
(an external disk). A RAW never goes inside `albums`: it lives in
`raw/<same album name>/` with its sidecar, so the album folder can be synced
without dragging gigabytes along.

## Media Names

Camera roll: `camera-roll/YYYY/YYYY-MM-DD_HH-MM-SS[_tag].ext`, in local time, so
a listing sorted by name is chronological. Useful tags: `screenshot`, `pano`,
`night`, `portrait`, `long-exposure`, `raw`, `edit`, `motion`; a name clash gets
`_2`.

Take the time from EXIF `DateTimeOriginal` first, then from the file name
(convert names written in UTC to local time), then from the video container or
the export metadata. A file with no real date goes to `inbox/00-review`, never
to a year guessed from the file's modification time.

Call and voice recordings follow the same date-first rule.

## Screenshots

Screenshots get their own folder, by year and date-first like the camera roll:
`data/media/photos/screenshots/YYYY/YYYY-MM-DD_HH-MM-SS.png`. Point the
screenshot tool there (for niri: `screenshot-path
"~/data/media/photos/screenshots/%Y/%Y-%m-%d_%H-%M-%S.png"` in
`~/.config/niri/config.kdl`; niri creates the year folder). Phone screenshots
that arrive with the camera roll belong here too. Screenshots without a date in
the name stay in the folder root.

## XDG User Directories

Suggested mapping:

```text
XDG_DESKTOP_DIR      -> ~/scratch/desktop
XDG_DOWNLOAD_DIR     -> ~/scratch/downloads
XDG_DOCUMENTS_DIR    -> ~/data/personal
XDG_PICTURES_DIR     -> ~/data/media/photos
XDG_MUSIC_DIR        -> ~/data/media/audio
XDG_VIDEOS_DIR       -> ~/data/media/video
XDG_TEMPLATES_DIR    -> ~/data/templates
XDG_PUBLICSHARE_DIR  -> ~/data/shared
XDG_PROJECTS_DIR     -> ~/dev
```

Keep the desktop empty or minimal. A desktop folder should not become a storage
system.

Apply this mapping and refresh Nautilus/GTK bookmarks with:

```bash
scripts/configure-xdg-user-dirs --apply
nautilus -q
```

## Mobile Devices

Use `scratch/tools/mobile` for transient device exchange. A file imported from a
device that is worth keeping goes into `data/inbox`, then into its object.

```text
scratch/tools/mobile/phone/
scratch/tools/mobile/tablet/
```

## Technology

Technology is for ownership, operation, and understanding of technical systems.
Classes have no numbers and there is no `admin` folder:

```text
technology/devices/     one folder per device: notes, diagnostics, calibration
technology/network/     routers, access points, VPN configuration
technology/servers/     one folder per host and its service stacks
technology/services/    one folder per external provider
technology/security/    encrypted exports only (see below)
technology/reference/   reusable technical notes
technology/archive/     retired devices, hosts, and services
```

Reusable installers belong in `library/software`, not in `technology`.

Do not keep secrets in `data`. If `data` is synced to a cloud, anything placed
there is uploaded, and most sync clients cannot exclude a subfolder reliably.
Private keys, recovery codes, product keys, and passwords belong in a password
manager. Files already encrypted by their own tool (for example an Aegis 2FA
export protected by a password) are the only exception.

## Work

Work follows the same rules, with the client as the main object:

```text
work/
  <client>/     contract/ invoices/ expenses/ projects/ shares/
  reference/    catalogs/ standards/ laws/ publications/ templates/ tools/
```

Inside `projects/`, one folder per job, named with the job code when one
exists; the phases inside it are the place where numbers make sense
(`10-inputs`, `20-design`, ... `50-deliverables`).

If `work` is also the working folder of another machine (an office PC, tools or
assistants that read files by path), plan the path changes there before
restructuring it.

## Sync Notes

- A move inside one sync pair stays a cheap server-side move only with clients
  that track renames (for example rclone `--track-renames`). Other clients
  turn it into a delete plus an upload, and a large reorganisation may trip
  their deletion guard and ask for a confirmation.
- A move between two pairs is always a delete on one side and an upload on the
  other.
- Some clients treat an emptied pair as something to repair, not as a wipe:
  retire the pair first, then clean up the remote folder.

## Writing from other projects

Read the home-layout skill before creating a folder anywhere in the home
directory or saving a result outside the working repository. Recommend a path
that follows this layout. Label exceptions and get agreement first. Keep new
files and folders out of the home root, data root and domain roots. Find the
existing class and add the object there. Automated intake can still receive
documents in the inbox. Use `inbox/00-review/<object>` for manual review.

- A large local collection belongs in its object, such as
  `library/games/<system>`. Check the actual sync roots. Before copying, verify
  a precise exclusion relative to the pair (for example `- /games/<system>/**`
  for a library pair using rclone filters) or confirm the folder is outside
  all pairs. A filter change may require a new alignment. Review the preview
  and keep a separate copy. An exclusion cannot protect secrets.
- Keep deliverables with their project. For a page to open in a sandboxed
  browser, copy the page and its assets to `~/scratch/downloads/<object>`.
  Verify browser access and keep the original somewhere durable.
- Start assistants from a repository or a disposable workspace. If already in
  data, change the working directory and pass explicit input paths. Redirect
  output before running tools. Use scratch for rebuildable output,
  `~/.cache/<tool>` for caches and `~/.local/state/<tool>` for state.
  Use `python3 -B` or `RUFF_CACHE_DIR` where appropriate. Preserve any
  attachments and settings until the owner reviews them.
- Use the password manager for safekeeping. When a service needs a secret on
  disk, use the system credential store or `~/.config/<tool>` with mode 700
  for the directory and 600 for files. Never print the values.

## Daily checks

Optional on Linux with systemd user services, Python 3.11+, `notify-send`,
`exiv2` and `ffprobe` on the user manager's search path. Confirm the local
time zone, paths and backups first. Adapt `policies/home-check.example.toml`
as `policies/home-check.toml`. From the checkout, inspect both reports.

```bash
/usr/bin/python3 -IB scripts/home-check
/usr/bin/python3 -IB scripts/media/reorder_roll.py
cat ~/.cache/home-organization/roll-{plan,duplicates}.tsv
```

The check returns 1 for findings. The camera plan uses local capture time.
Automatic mode stops the whole batch and sends a notification for duplicates,
years outside 2000 through the current year, or unclassified files including
those without a capture date. Recent writes (five minutes) and empty files
defer the batch. Manual `--apply` without `--automatic` bypasses these checks
and can send undated files to review. Inspect both reports before using it.

At 09:45 the roll service builds and checks a single plan, then renames at
most 200 files and at most one tenth of the local roll. It leaves existing
destinations and empty directories intact. A sync client may count renames
as deletions. Its last synced count and other pending changes determine its
actual limit. Review any stop in the client.

At 10:15 the layout service compares all findings by category and path with
`~/.local/state/home-organization/findings.json`. The first run of `--notify`
records a silent baseline. Subsequent runs report additions only, without
listing filenames in notifications. Both timers catch up after missed runs.

To opt in after reviewing the plan, link the files from the checkout.
Check for existing links first. The last command enables real renames.

```bash
mkdir -p ~/.local/bin ~/.config/systemd/user
ln -s "$PWD/scripts/home-check" ~/.local/bin/home-check
ln -s "$PWD/scripts/media/reorder_roll.py" ~/.local/bin/camera-roll
ln -s "$PWD"/systemd/{home-check,camera-roll}.{timer,service} ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user start home-check.service
systemctl --user enable --now home-check.timer camera-roll.timer
```

Use `systemctl --user list-timers home-check.timer camera-roll.timer` to
check the schedule and `systemctl --user disable --now camera-roll.timer`
to stop future renames. Run `python3 -IB tests/test_daily.py` for isolated tests.

## Disposable workspace

Use `~/scratch/downloads` for browser access and `desktop` for desktop items.
Put drafts and exports under `work/<job>`, reusable disposable material under
`tools/<tool>` and test profiles or virtual environments under `tests/<bench>`.
Name each directory for its task. Keep unique originals in durable storage.
The daily check reports misplaced entries and items with no changes anywhere
in the tree for 30 days (override `scratch_max_days` in the policy).
Review sizes, copies, dependencies and open handles. Leave anything open or
changed within 48 hours in place. Never delete without an approved list.

XDG music and pictures cover the entire audio and photos collections. The
file manager can point more directly to the music collection, camera roll
and screenshots. Keep application permissions and capture paths intact.
See [external backup](external-backup.md) for exclusions, the disk indicator,
verified restores and recovery on a replacement computer.
