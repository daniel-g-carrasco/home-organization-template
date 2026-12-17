"""Shared disk identity, lifecycle and exclusion between backup and restore."""
import contextlib
import fcntl
import json
import os
import re
import signal
import subprocess as sp
import time
from pathlib import Path

HOME = Path.home()
CONF = Path(os.getenv('XDG_CONFIG_HOME', HOME / '.config')) / 'backup-disco'
STATE = Path(os.getenv('XDG_STATE_HOME', HOME / '.local/state')) / 'backup-disco'


def configure():
    os.umask(0o077)
    os.environ.pop('LD_LIBRARY_PATH', None)
    os.environ['PATH'] += ':/usr/local/bin:/usr/sbin'
    for key in ('RESTIC_PASSWORD', 'RESTIC_PASSWORD_COMMAND', 'RESTIC_REPOSITORY', 'RESTIC_REPOSITORY_FILE'):
        os.environ.pop(key, None)
    os.environ['RESTIC_PASSWORD_FILE'] = str(CONF / 'restic-password')


@contextlib.contextmanager
def lock():
    STATE.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (STATE / 'run.lock').open('a') as handle:
        fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def busy():
    try:
        with lock():
            return False
    except BlockingIOError:
        return True


def output(*args):
    return sp.check_output(args, text=True).strip()


def instance():
    units = list((CONF.parent / 'systemd/user/default.target.wants').glob('backup-disco@*.service'))
    if len(units) != 1:
        raise RuntimeError('Expected exactly one enabled backup-disco instance')
    unit = units[0].name
    path = output('systemd-escape', '-up', unit.split('@')[1].removesuffix('.service'))
    if not re.fullmatch(r'/dev/disk/by-uuid/[a-fA-F0-9-]+', path):
        raise RuntimeError('Invalid disk instance')
    return unit, Path(path)


def clear_device(dev):
    rows = output('lsblk', '-nrpo', 'PATH,TYPE', str(dev)).splitlines()
    found = [line.split()[0] for line in rows if line.endswith(' crypt')]
    if len(found) > 1:
        raise RuntimeError('Ambiguous device')
    return found[0] if found else None


def mountpoint(device):
    p = sp.run(['findmnt', '-Jn', '-o', 'TARGET', '-S', device],
               capture_output=True, text=True, check=False)
    if p.returncode == 1 and not p.stderr:
        return None
    p.check_returncode()
    mounts = json.loads(p.stdout)['filesystems']
    if len(mounts) != 1:
        raise RuntimeError('Ambiguous mount')
    return Path(mounts[0]['target'])


def disk(action, device, *args):
    output('udisksctl', action, '--no-user-interaction', '-b', str(device), *args)


def close_disk(dev, eject):
    # Fail closed: never lock on unmount failure or power down on lock failure.
    c = clear_device(dev)
    if c:
        if mountpoint(c):
            disk('unmount', c)
        disk('lock', dev)
    if eject:
        disk('power-off', dev)


class Cancelled(Exception):
    pass


class Interruptible:
    def __init__(self):
        self.cancelled = False
        self.child = None

    def stop(self, *_):
        self.cancelled = True
        if self.child is not None and self.child.poll() is None:
            self.child.send_signal(signal.SIGINT)

    def check(self):
        if self.cancelled:
            raise Cancelled

    def run_restic(self, repo, command, *args, readonly, log=None, consume=None):
        self.check()
        flags = ['--no-lock', '--no-cache'] if readonly else []
        with sp.Popen(['restic', *flags, '-r', str(repo), command, *args],
                      stdout=sp.PIPE if consume else log, stderr=log,
                      text=True, errors='replace') as proc:
            self.child = proc
            try:
                if self.cancelled:
                    self.stop()
                if consume:
                    consume(proc.stdout)
                rc = proc.wait()
            except BaseException:
                if proc.poll() is None:
                    proc.send_signal(signal.SIGINT)
                proc.wait()
                raise
            finally:
                self.child = None
        self.check()
        if rc and not (command == 'backup' and rc == 3):
            raise RuntimeError(f'restic {command} ({rc})')
        return rc


class Volume:
    def __init__(self, dev):
        self.dev = dev
        self.unlocked_here = False
        self.mounted_here = None

    def open(self, check, *, readonly=False):
        check()
        if not self.dev.exists():
            raise RuntimeError('Disk unavailable')
        clear = clear_device(self.dev)
        if not clear:
            options = ['--read-only'] if readonly else []
            disk('unlock', self.dev, '--key-file', str(CONF / 'luks.key'), *options)
            self.unlocked_here = True
            for _ in range(20):
                clear = clear_device(self.dev)
                if clear:
                    break
                time.sleep(.5)
            if not clear:
                raise RuntimeError('No unlocked partition')
        check()
        root = mountpoint(clear)
        if root is None:
            options = ['--options', 'ro'] if readonly else []
            disk('mount', clear, *options)
            self.mounted_here = clear
            root = mountpoint(clear)
        check()
        if not root or not root.is_absolute():
            raise RuntimeError('Missing mount')
        repo = root / 'restic'
        config = repo / 'config'
        if repo.is_symlink() or config.is_symlink() or not config.is_file():
            raise RuntimeError('Missing repository')
        return repo

    @contextlib.contextmanager
    def reading(self, check):
        # Leave an existing mount or unlocked mapping in its initial state.
        try:
            yield self.open(check, readonly=True)
        finally:
            if self.mounted_here:
                disk('unmount', self.mounted_here)
            if self.unlocked_here:
                disk('lock', self.dev)
