# Naming Policy

Use names that are readable, portable, and shell-friendly.

## Domains And Classes

Domains (`personal`, `work`, `media`, ...) and classes, the first level under a
domain (`personal/banks`, `technology/devices`), are:

- lowercase English;
- words separated by hyphens;
- never `admin`, `misc`, `other`, or `documents`.

## Objects

Names inside an object are free, in whatever language makes them readable,
spaces included. Put the ISO date first when the item has one:

```text
personal/vehicles/family-car/
personal/events/2024-05 lost wallet/
library/travel/2025-06-mountain-hike/
```

## Files

Inside an object files stay flat. Prefer names that contain:

- the date, first;
- the institution, client, project, or device;
- the document type;
- a version only when meaningful.

Example:

```text
2026-05-18 bank statement.pdf
2026-05 project-name final report.pdf
```

## Media And Recordings

Photos, videos, call recordings, and voice recordings are named date first, in
local time, so a listing sorted by name is chronological:

```text
camera-roll/2025/2025-07-14_18-32-05.jpg
camera-roll/2025/2025-07-14_18-32-05_pano.jpg
call-recordings/2026/2026-03-02_10-15-40_<contact>_out.m4a
```

The pattern is `YYYY-MM-DD_HH-MM-SS[_tag].ext`. A file with no real date goes
to `inbox/00-review`, never to a year guessed from its modification time. See
`docs/target-layout.md` (Media Names).

## Number Prefixes

Use numbers only where order is real, such as the phases of a project:

```text
10-inputs/
20-design/
30-calculations/
40-drawings/
50-deliverables/
```

`00-review/` is the one standing exception: a holding area for files waiting
for a decision. Do not number domains or classes, and do not use numbers just
to make a folder appear first.
