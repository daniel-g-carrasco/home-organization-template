# Principles

## Separate Domains From Storage Mechanics

Folders should describe why a file exists, not merely its extension or the app
that created it.

Good durable domains:

- `personal`
- `work`
- `community`
- `technology`
- `library`
- `media`
- `shared`
- `archive`

Code is not a domain of `data`: it lives in `~/dev`, and finished side projects
go to `data/archive/projects`.

Weak top-level domains:

- `pdf`
- `misc`
- `new`
- `old stuff`
- `desktop backup`

## Use Three Home Roots

Use a small number of stable roots:

```text
~/data/      durable files
~/dev/       source repositories
~/scratch/   temporary and rebuildable work
```

This keeps backup policy, search behavior, and device migration easier to
reason about.

## Organise By Object

Inside a domain, sort by object, not by kind of document. An object is a thing
with a life that accumulates papers: a car, a bank account, a home, a phone
line, a client, a purchase with a warranty. Each gets one folder, and its
papers stay flat inside it with the date first.

Sorting by kind (`admin/banking/statements`, `admin/transport/subscriptions`)
produces deep trees of folders with one or two files, and splits a single story
across several places. Two exceptions keep the papers where people look for
them: taxes are filed by year, and an event that touches several objects (a
lost wallet, a theft) gets its own dated folder.

See [target-layout.md](target-layout.md) for the rules and an example tree.

## Number Only Real Phases

Do not number domains, classes, or objects. Numbers are useful only where order
is real, such as the phases of a project:

```text
10-inputs
20-design
30-calculations
40-drawings
50-deliverables
```

`00-review` is the one standing exception: a holding area for files waiting for
a decision.

## Archive In Context First

Prefer contextual archives:

```text
data/technology/archive/retired-device/
```

A finished object can also simply stay in its class: a sold car in
`personal/vehicles`, a closed job in its client's `projects`.

Use the global `data/archive` for whole historical domains, old life contexts,
and finished side projects that no longer fit an active domain.

## Keep Inboxes Small

An inbox is temporary. It should make uncertainty visible, not hide unfinished
organization forever.

Review inbox folders periodically and move files into their final domain.

## Snapshot Boundary Follows Value

The three roots already separate content by human value: irreplaceable,
reproducible, disposable. On filesystems that support cheap point-in-time
snapshots (Btrfs, ZFS), this separation should map onto the snapshot
boundary itself.

A snapshot of `~` is most useful when it captures only what is small,
slowly-changing, and not protected by another mechanism: typically the
dotfile region (`~/.config`, `~/.local`, `~/.ssh`, browser profiles).
Bulk content with its own protection should be excluded from that scope:

- `~/.cache`: regenerable, no value;
- `~/dev`: git remote is the source of truth;
- `~/scratch`: disposable by contract;
- `~/data`: covered by external backup or its own snapshot policy.

On Btrfs this is realized by making each of those a separate (possibly
nested) subvolume. See [btrfs-snapshot-strategy.md](btrfs-snapshot-strategy.md)
for the concrete layout. On filesystems without subvolumes the same
principle applies through other tools (per-directory backup, exclude lists)
and the layout itself does not change.
