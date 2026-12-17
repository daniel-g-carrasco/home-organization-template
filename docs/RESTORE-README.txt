EXTERNAL HOME BACKUP | LINUX RECOVERY

This encrypted LUKS2 volume holds an ext4 filesystem and a restic repository
at its root in the restic directory. This file is inside the encryption.
Keep a copy of the opening instructions and the expected UUIDs separately.
Do not format the volume or initialize another repository.

1. Use a trusted Linux system with sudo, cryptsetup, util-linux and a recent
restic supporting restore --verify and --overwrite never. Use distribution
packages or verify the upstream downloads as described here.
https://github.com/restic/restic/releases/latest
https://restic.readthedocs.io/en/stable/020_installation.html

Retrieve the recovery passphrase and the separate repository password from
your independent password vault. Enter them only at the respective prompts.
Stop at any error. Make sure no other process is using the disk. If already
mounted, skip to step 3 and set M to the verified mount point.

2. Match the encrypted partition UUID with the independent record. Replace
ENCRYPTED_UUID before running the commands. Enter the LUKS passphrase.

  lsblk -o NAME,SIZE,TYPE,FSTYPE,LABEL,UUID,MOUNTPOINTS
  U=ENCRYPTED_UUID
  sudo cryptsetup open --type luks2 --readonly "/dev/disk/by-uuid/$U" backup-recovery
  sudo blkid /dev/mapper/backup-recovery

Check the inner filesystem UUID and type. For cleanly unmounted ext4 only,
use a read-only mount without journal replay. Seek help after an unclean
shutdown or for a different filesystem.

  M=$(sudo mktemp -d /mnt/backup.XXXXXXXX)
  sudo mount -t ext4 -o ro,noload,nosuid,nodev,noexec /dev/mapper/backup-recovery "$M"
  sudo cat "$M/RESTORE-README.txt"

3. Use the same shell and a system-wide restic available to sudo. Enter
the repository password when restic asks. Use --no-lock only with no writers.

  r() {
    sudo env -u RESTIC_PASSWORD -u RESTIC_PASSWORD_FILE -u RESTIC_PASSWORD_COMMAND \
      restic --no-lock --no-cache -r "${M:?}/restic" "$@"
  }
  r snapshots
  ID=latest
  r ls "$ID" /

Choose a snapshot ID in place of latest if needed. Set SOURCE to the original
absolute home path reported in the snapshot. Use a fresh directory on another
encrypted filesystem with enough free space. Adjust /var/tmp if necessary.

  SOURCE=/absolute/path/from/snapshot
  r ls "$ID" "$SOURCE"
  df -h /var/tmp
  D=$(sudo mktemp -d /var/tmp/restore.XXXXXXXX)
  echo "$D"

Choose ONE alternative. Replace folder and name.txt with the actual names.
Avoid wildcards in --include. Create a fresh D for every restore.

  r restore "$ID:$SOURCE/folder" --include '/name.txt' --target "${D:?}" --verify --overwrite never

  r restore "$ID:$SOURCE/folder" --target "${D:?}" --verify --overwrite never

  r restore "$ID:$SOURCE" --target "${D:?}" --verify --overwrite never

Verify the result and inspect D before using it. For a full home use a
separate administrator account, with the owner signed out and sync stopped.
Keep the initial home. Check numeric ownership, permissions and attributes
before migrating into an empty home. Recreate excluded credentials separately.

4. Leave the mount and close any files. Only if you opened it in step 2,
unmount and close in this order. Stop on failure. Remove only the empty
mount point created in step 2. Keep D. Safely eject before disconnecting.

  sudo umount "${M:?}" && sudo cryptsetup close backup-recovery
  sudo rmdir "${M:?}"
