# Encrypted external backup

Use one dedicated LUKS2 volume with a **pre-existing** restic repository
in its top-level `restic` folder. This tool neither formats the device nor
initializes a repository. Test recovery and store independent recovery
credentials before enabling it. An account with the key files can unlock it.
Do not place keys in a repository, synchronized data or scratch.

## Setup

Requires Linux, Python 3.11+, systemd user services, util-linux, UDisks,
restic, notify-send and xdg-open. Confirm that restic is in the service PATH.
Prepare `~/.config/backup-disk` privately (directory mode 700, files 600).
Provide `luks.key` for the volume, `restic-password` for the repository
and `exclude.txt` with reviewed restic patterns from `policies/restic-exclude.example`. Exclude the credentials,
scratch and disposable caches. Keep independent copies of irreplaceable files.
Verify the UUID of the **encrypted partition**. Never replace a live script
or unit during a job. With the disk disconnected, from the checkout run

```bash
install -d ~/.local/bin ~/.config/systemd/user
ln -s "$PWD/scripts/backup-disk" ~/.local/bin/backup-disk
ln -s "$PWD/scripts/backup-restore" ~/.local/bin/backup-restore
install -m 644 systemd/backup-disk@.service ~/.config/systemd/user/
systemctl --user daemon-reload
unit="backup-disk@$(systemd-escape -p "/dev/disk/by-uuid/$UUID").service"
systemctl --user enable "$unit"
~/.local/bin/backup-disk --init
~/.local/bin/backup-disk --status
```

Set `UUID` first. Enable exactly one instance. The unit runs on device
appearance or login if already connected. When upgrading, first disable the
previous instance with the disk disconnected. Move the private configuration
and state directories, keep `state.json` intact and update both command links.
Check that `exclude.txt` covers the new credentials directory before enabling
the service. Install the matching panel plugin and verify `backup-disk --status`.
`--init` imports `last-success` and `verified-month` from the state directory
only when there is no JSON state. The old script also marked incomplete reads as successes.
Check the previous run before relying on that timestamp.

## Operation

The sole state is `~/.local/state/backup-disk/state.json`, atomically replaced
by the script. Use `backup-disk --status` for a fresh view including elapsed age, connection
and the keep switch. A missing success or one at least seven days old is overdue.
Only the script decides this. A stale running flag without a lock becomes an
error in the view. Phase transitions are immediate. During the copy, restic
JSON updates the counters and ETA at most once per three seconds. The percentage
describes the copy. Pruning and checks can take time after it reaches 100%.

`--start` and `--stop` request the user unit. SIGTERM interrupts the active
restic subprocess and waits for it. Unlock, mount and close operations finish
before the script exits. A stopped or partial backup never advances the success
time. Cleanup skips retention after a partial read. Successful copies use
the retention policy in the script and a monthly prune with rotating data check.
The other runs check repository metadata. The job inhibits sleep until closure.
Use the normal stop command and wait for closure before unplugging.

`--keep` toggles `~/.config/backup-disk/keep-powered-on`. It only skips power-off.
The job still unmounts and locks the disk. `--eject` requires an idle job,
then unmounts, locks and powers down, stopping on failure. `--log` opens
`last.log`. For startup or closure failures also inspect
`journalctl --user -u "$unit"` privately. Logs may contain file names.

## Scope and retention

Back up a home to an existing encrypted volume independently of sync rules.
The recovery example assumes LUKS2 with a passphrase slot held in an
independent password vault and a second key slot for the unattended job.
Store the separate restic password in the vault too. Record the outer
partition UUID and the inner filesystem UUID independently. The top-level
filesystem in the [recovery sheet](RESTORE-README.txt) is ext4. Adapt the sheet
before deployment if the filesystem or layout differs.

The [example exclusions](../policies/restic-exclude.example) keep recovery
credentials, temporary work, caches and trash out of the repository. Check
for unique data before excluding any more trees. `--exclude-caches` respects
valid cache tags. `--one-file-system` limits traversal of other filesystems.
Inspect mounts, symlinks and local-only data separately. The source is the
user's home, so plan separate recovery for system software and other volumes.

After a complete copy, `forget` keeps the union of the latest five snapshots
and representatives from 14 daily, eight weekly, 24 monthly and ten yearly
periods containing snapshots, grouped by host and paths.
[Retention rules](https://restic.readthedocs.io/en/stable/060_forget.html)
can overlap. The first maintenance cycle of the month runs `prune` and
`check --read-data-subset=n/6`, where n is the calendar month modulo six,
plus one. A successful check records the month. Later runs use `check`.
Rotating samples of a changing repository do not establish that all current
packs were read. Schedule a separate full read if needed.
[Repository checks](https://restic.readthedocs.io/en/stable/045_working_with_repos.html).

## Recover a file or directory

Keep the entire checkout, including [backup_disk.py](../scripts/backup_disk.py)
and [RESTORE-README.txt](RESTORE-README.txt). Both commands locate these via the resolved
script path. Use current restic with `restore --verify --overwrite never`.
Run `backup-restore` with no arguments for usage. A path alone prints a plan
without touching the disk. Relative paths start at the home directory.

If you need to recover before another automatic backup, start with the disk
disconnected. Check that the enabled instance is idle and unmasked. With
`unit` set as in Setup, [temporarily mask that instance](https://man7.org/linux/man-pages/man1/systemctl.1.html)
and confirm that its load state is `masked` before connecting.

```bash
systemctl --user show -p ActiveState -p LoadState "$unit"
systemctl --user mask --runtime "$unit"
systemctl --user show -p LoadState --value "$unit"
```

Stay in the same login session. `--list` opens the volume to list snapshots.
Check the time and outcome before accepting `latest`. Replace the sample
paths and ID with values from the chosen snapshot.

```bash
backup-restore --list
backup-restore data/library/books/notes.txt
backup-restore data/library/books/notes.txt --apply
backup-restore data/library/books --snapshot 0123abcd --dest "$HOME/scratch/tests/books-copy" --apply
diff -qr --no-dereference "$HOME/data/library/books" "$HOME/scratch/tests/books-copy/books"
```

[The restore command](../scripts/backup-restore) shares the job lock with backup
and eject. It uses the local key if the volume is locked, requests read-only
access for new mappings and mounts, and releases only what it opened, even
on failure. A pre-existing mount is left as found. No other writers may
access the repository during these reads. The command leaves the backup
record alone. A [verified copy](https://restic.readthedocs.io/en/stable/050_restore.html)
goes into a new private directory under `~/scratch/tests`, preserving the
selected name. A custom directory must be absent with an existing parent,
outside the source and backup disk. Inspect any incomplete copy after errors.

For an existing file or folder, preferably compare the separate copy first.
Stop all writers and pause sync before replacing a version. Review downstream
deletions that a folder replacement might trigger. Only when needed, use

```bash
backup-restore data/library/books/notes.txt --snapshot 0123abcd --replace-original --apply
```

This instead stages in `~/.local/state/backup-disk/originals/restore-*`.
After the read session closes, GNU `diff -qr --no-dereference` compares
contents. Errors or identical contents stop the exchange. Type `REPLACE`
only after reviewing differences. The [atomic exchange](https://www.gnu.org/software/coreutils/manual/html_node/mv-invocation.html)
requires recent GNU `mv --exchange --no-copy` and a single supporting
filesystem. The previous version stays at the printed staging path.
The home root, direct children, backup configuration and state, symlink
paths and mount points are protected. Avoid nested mounts.

Once done, safely eject with `backup-disk --eject`. Disconnect, then run
`systemctl --user unmask --runtime "$unit"` only if you applied the mask.

## Recovery without the original computer

Keep an independent copy of the [Linux recovery instructions](RESTORE-README.txt).
The backup writes this sheet at the root of the unlocked volume before
unmounting, replacing it atomically only if its bytes changed. It cannot be read
from the encrypted disk before unlocking. No executable is bundled. Obtain
a trusted native package or [verify upstream downloads](https://restic.readthedocs.io/en/stable/020_installation.html)
independently. A colocated digest cannot authenticate the binary on its own.

On a trusted Linux system, match the outer UUID, [open LUKS read-only](https://man7.org/linux/man-pages/man8/cryptsetup-open.8.html)
using the recovery passphrase and verify the inner UUID. Follow the
commands on the sheet for [clean ext4 without journal replay](https://www.kernel.org/doc/html/latest/admin-guide/ext4.html).
Use `--no-lock` only with no writers. The sheet's `r` function prompts for
the repository password. Choose a snapshot and restore one file, a directory
or a complete home into a fresh private destination. Never paste secrets into
the command line. Unmount before closing LUKS.

### Replacement computer

1. Reinstall the operating system. From a separate administrator account,
   keep the owner logged out, with sync and automatic jobs stopped. Compare
   numeric ownership in the snapshot with the new account.
2. Follow the recovery sheet, including the `r` function and the values
   of `ID` and `SOURCE`. Check space with `r stats "$ID"` and `df -h`. Choose
   a fresh private staging directory `D` on a different encrypted disk
   from the backup. Restore the entire home with
   `r restore "$ID:$SOURCE" --target "${D:?}" --verify --overwrite never`.
   The contents land directly under `D`. Check the exit code, ownership,
   permissions, hidden files and important samples before migration.
3. Close and disconnect the disk before logging in. Preserve the initial
   home separately. Prepare an empty final directory. Set `NEW_HOME` to its
   absolute path and inspect `sudo rsync -aHAXn --numeric-ids "${D:?}/" "${NEW_HOME:?}/"`.
   Remove the dry-run `n` only after review. Check the result, including
   top-level permissions, and restore security labels where applicable.
4. Recreate excluded directories, applications, credentials and links.
   Preserve the tested recovery slot when provisioning the new machine key.
   Check the enabled unit and local paths. Compare with remote data before
   resuming sync. Keep the prior home until the migration is verified.

## Recovery drills

Record actual results and dates separately. A planned check is not evidence
of a successful restore.

| Check | Evidence to collect |
| --- | --- |
| V1 | Compare `snapshots` and `stats latest` to expected coverage and the job log. |
| V2 | Optional full `check --read-data` result, distinct from monthly samples. |
| V3 | Compare an independent checksum manifest to recovered data. Record known source defects separately. |
| V4 | Restore one file and compare using `cmp`. |
| V5 | Restore a folder and inspect `diff -rq`. |
| V6 | Unlock with the recovery passphrase and list snapshots using only the independent vault. |
| V7 | Compare two snapshots with `restic diff` and recover an earlier version of a changed file. |

Run `python3 -IB -m unittest discover -s tests` for simulated volume tests.
When restic is installed, an integration test also creates and reads a
disposable local repository. No physical backup device is required.

## Optional Noctalia panel

Install the API 24 plugin folder `noctalia/disk_backup` in
`~/.local/share/noctalia/plugins/` if the distribution does not provide it.
Upgrade the script **before** enabling the plugin. Use
`noctalia msg plugins enable lucciola/disk_backup`. Define this widget and
add `"disk-backup"` to the existing bar list without replacing other entries.

```toml
[widget.disk-backup]
type = "lucciola/disk_backup:indicator"
```

Use `noctalia msg config-reload` when convenient. The indicator shows while
connected, busy, overdue or in error. It uses only the script's interface.
For isolated testing use `python3 -IB tests/test_backup.py`. The fake PATH
contains no real disk utilities or backup client.
