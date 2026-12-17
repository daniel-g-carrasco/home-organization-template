"""Plan chronological camera roll names. Only --apply may rename files.

--automatic adds the unattended limits, freshness checks and notifications.
The TSV reports are for humans. Apply the same in-memory plan we inspected.
"""
import argparse
import csv
import ctypes
import fcntl
import os
import stat
import sys
import time
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))
from layout_common import SKIP_FILES, notify, settings
from media import medianame as mn

DATA = Path.home() / 'data'
ROLL = DATA / 'media/photos/camera-roll'
OUT = Path.home() / '.cache/home-organization'
LIMIT = 200


def snapshot():
    """Never follow links, skip transient sync downloads, fail on walk errors."""
    def fail(error):
        raise error

    if ROLL.resolve() != ROLL:
        raise ValueError('linked camera root')
    files = {}
    for folder, dirs, names in os.walk(ROLL, onerror=fail):
        dirs[:] = [d for d in dirs if d != '.cache']
        if any((Path(folder) / d).is_symlink() for d in dirs):
            raise ValueError('linked directory')
        for name in sorted(names):
            if name in SKIP_FILES or name.endswith(('.~tmp', '.part', '.partial', '.crdownload')):
                continue
            path = Path(folder) / name
            info = path.lstat()
            if not stat.S_ISREG(info.st_mode):
                raise ValueError('non-regular file')
            files[path] = (info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)
    return files


def in_place(p):
    return mn.DATED.fullmatch(p.name) and p.parent == ROLL / p.name[:4]


def duplicates(files):
    # Equal contents imply equal sizes. Avoid reading the entire library daily.
    sizes = Counter(info[1] for info in files.values())
    groups = defaultdict(list)
    for p, info in files.items():
        if sizes[info[1]] > 1:
            groups[mn.digest(p)].append(p)
    for group in groups.values():
        first, *others = sorted(group, key=lambda p: (not in_place(p), len(p.name), p))
        for other in others:
            yield other, first


def plan_moves(files, duplicates):
    candidates = sorted((p for p in files.keys() - duplicates.keys() if not in_place(p)),
                        key=lambda p: (p.name, p))
    exif = mn.exif_dates([str(p) for p in candidates])
    used = set(files)
    review = settings().get('undated_folder', 'undated')
    if not review or '/' in review or review in ('.', '..'):
        raise ValueError('invalid review folder')
    for p in candidates:
        dt, source = mn.shot_time(str(p), exif)
        if source == 'mtime':
            base = DATA / 'inbox/00-review' / review / p.stem
            ext = p.suffix
        else:
            base = ROLL / f'{dt.year:04}' / mn.stem(dt, mn.tag_for(p.name))
            ext = mn.ext_for(p.name)
        dest = Path(f'{base}{ext}')
        n = 1
        while dest in used or os.path.lexists(dest):
            n += 1
            dest = Path(f'{base}_{n}{ext}')
        used.add(dest)
        yield p, dest, source


def report(name, rows):
    with (OUT / f'roll-{name}.tsv').open('w', newline='') as stream:
        writer = csv.writer(stream, delimiter='\t', lineterminator='\n')
        for src, dst, *extra in rows:
            writer.writerow([os.path.relpath(src, ROLL), os.path.relpath(dst, ROLL), *extra])


def rename_new(src, dst):
    """Linux renameat2 with RENAME_NOREPLACE, including concurrent downloads."""
    if dst.parent.resolve() != dst.parent or src.resolve() != src:
        raise ValueError('linked path')
    dst.parent.mkdir(parents=True, exist_ok=True)
    libc = ctypes.CDLL(None, use_errno=True)
    if libc.renameat2(-100, os.fsencode(src), -100, os.fsencode(dst), 1):
        err = ctypes.get_errno()
        raise OSError(err, os.strerror(err), dst)


def run(args):
    files = snapshot()
    dups = dict(duplicates(files))
    plan = list(plan_moves(files, dups))
    report('plan', plan)
    report('duplicates', dups.items())
    years = Counter(dst.parent.name for _, dst, how in plan if how != 'mtime')
    odd = sorted(y for y in years if not 2000 <= int(y) <= date.today().year)
    unknown = sum(how == 'mtime' or p.suffix.lower() not in mn.IMG_EXT | mn.VID_EXT
                  for p, _, how in plan)
    print(f'Files {len(files)}, planned {len(plan)}, duplicates {len(dups)}, '
          f'years {dict(years)}, suspicious {odd}, unclassified {unknown}')
    print(OUT / 'roll-plan.tsv')
    if not args.apply:
        return
    if args.automatic:
        if odd or dups or unknown:
            notify('Camera roll', f'Stopped. Suspicious years {len(odd)}, duplicates {len(dups)}, '
                   f'unclassified {unknown}. See ~/.cache/home-organization/roll-*.tsv')
            return
        limit = min(LIMIT, len(files) // 10)
        if plan and limit == 0:
            notify('Camera roll', 'Check the sync deletion limit before renaming.')
            return
        if any(files[p][1] == 0 or files[p][2] > (time.time() - 300) * 1e9 for p, _, _ in plan):
            print('Recent or empty files, deferring this batch')
            return
        if len(plan) > limit:
            print(f'Batch limit {limit}, deferred {len(plan) - limit}')
        plan = plan[:limit]
    if plan and snapshot() != files:
        raise RuntimeError('Camera roll changed during scan')
    for src, dst, _ in plan:
        rename_new(src, dst)
    print(f'Renamed {len(plan)}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply', action='store_true')
    parser.add_argument('--automatic', action='store_true')
    args = parser.parse_args()
    try:
        OUT.mkdir(mode=0o700, parents=True, exist_ok=True)
        with (OUT / 'roll.lock').open('a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            run(args)
    except Exception:
        if args.automatic and args.apply:
            notify('Camera roll', 'Check journalctl --user -u camera-roll.service')
        raise
