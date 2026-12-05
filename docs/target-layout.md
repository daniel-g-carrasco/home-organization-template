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
  library/            books/ fonts/ games/ software/ travel/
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
  screenshots/
  mobile/
    phone/
    tablet/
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

Use `scratch/mobile` for transient device exchange. A file imported from a
device that is worth keeping goes into `data/inbox`, then into its object.

```text
scratch/mobile/phone/
scratch/mobile/tablet/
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
