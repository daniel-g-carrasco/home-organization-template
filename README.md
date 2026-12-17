# Home Organization Template

A portable, script-friendly home folder model for Linux workstations and
personal devices.

The goal is to separate valuable data, source code, and temporary work so the
same structure can be reproduced across machines without relying on memory or
one-off cleanup decisions.

## Core Model

```text
~/data/      valuable personal, professional, media, and reference files
~/dev/       source repositories and development workspaces
~/scratch/   temporary, generated, rebuildable, or disposable work
```

Keep normal Linux application state in the standard dot directories unless you
have an intentional reason to move it. This template is about human-managed files,
not replacing `.config`, `.local`, or `.cache`.

Inside `~/data`, files are organised by object, not by kind of document: one
folder per thing with a life that accumulates papers (a car, a bank account, a
home, a client), taxes by year, events for stories that cross several objects,
and no `admin` or `misc` folders. Numbers appear only where order is real, such
as the phases of a project. See `docs/target-layout.md`.

## Quick Start

Preview the folder skeleton:

```bash
scripts/bootstrap-layout --dry-run
```

Create the folder skeleton:

```bash
scripts/bootstrap-layout
```

Configure XDG user directories and file-manager bookmarks:

```bash
scripts/configure-xdg-user-dirs --apply
nautilus -q
```

Preview folder guide files:

```bash
scripts/install-folder-readmes
```

Install folder guide files:

```bash
scripts/install-folder-readmes --apply
```

Audit application configs for stale paths:

```bash
scripts/audit-application-paths
```

Preview where the documents in `~/data/inbox` would be filed:

```bash
scripts/inbox-triage
```

## Repository Map

- `docs/principles.md`: rules and tradeoffs behind the layout.
- `docs/target-layout.md`: object rules, example tree, media names, work
  shape, XDG mapping, and sync notes.
- `docs/migration-workflow.md`: conservative migration process.
- `docs/folder-guides.md`: local `00-readme.md` policy.
- `docs/backup-policy.md`: backup and sync boundaries.
- `docs/application-paths.md`: XDG, file-manager, browser, mail, media, and
  app-specific path integration.
- `docs/folder-icons.md`: Nautilus/GIO folder icons resolved from the active
  icon theme for the organized home layout.
- `docs/btrfs-snapshot-strategy.md`: optional Btrfs subvolume layout that
  aligns the three-root model with snapshot scope (Btrfs-only).
- `docs/inbox-triage.md`: automatic filing proposals for documents that land
  in `~/data/inbox` (text extraction, OCR, rules, notification).
- `policies/backup-exclude.example`: example exclusion file for backup tools.
- `policies/naming.md`: naming conventions.
- `policies/triage-rules.example.toml`: example inbox triage rules; copy it to
  `policies/triage-rules.toml` and adapt the destinations.
- `templates/folder-readme.md`: template for folder-local guide files.
- `scripts/bootstrap-layout`: creates the target skeleton.
- `scripts/install-folder-readmes`: creates concise `00-readme.md` guides.
- `scripts/configure-xdg-user-dirs`: points XDG user directories and GTK
  bookmarks to the organized layout.
- `scripts/audit-application-paths`: reports application config files that
  still reference old home paths.
- `scripts/configure-folder-icons`: assigns theme-provided folder icons to the
  primary organized folders.
- `scripts/inbox-triage`: proposes and applies destinations for the files in
  `~/data/inbox` (`--notify` for the desktop notification, `--apply` to move).
- `systemd/inbox-triage.path`, `systemd/inbox-triage.service`: user units that
  run the triage when `~/data/inbox` changes.
- `scripts/home-check`: read-only health check that reports drift (loose
  files, application state and secrets inside `data`, media off the naming
  pattern, folders outside every sync pair); settings in
  `policies/home-check.example.toml`.
- `systemd/home-check.timer` and `systemd/camera-roll.timer` provide optional
  daily checks and guarded renaming. Read [setup and limits](docs/target-layout.md#daily-checks)
  and inspect the plan from `scripts/media/reorder_roll.py` before enabling.
- `llm/skills/home-layout/SKILL.md`, `scripts/install-llm-skill`: the short
  version of the rules for AI assistants (Claude Code, Codex and others), to
  adapt to your tree and link into their skill folders.
- `AGENTS.md`: rules for working in this repository.

## Safety Rule

Do not begin by deleting or moving everything. Create the target skeleton,
migrate one domain at a time, verify backups, and only then remove old sources.

Never use `~/scratch` as a parking place for the only copy of a file: it is
disposable by contract, so that is a deletion with a delay.
