"""Local capture time and chronological names for photos and videos."""
import hashlib
import json
import os
import re
import subprocess
from datetime import UTC, datetime

DATED = re.compile(r'^\d{4}-\d\d-\d\d_\d\d-\d\d-\d\d(_[a-z-]+)?(_\d+)?\.[a-z0-9]+$')
IMG_EXT = {'.jpg', '.jpeg', '.png', '.dng', '.heic', '.webp', '.raf', '.rw2', '.gif'}
VID_EXT = {'.mp4', '.mov', '.3gp', '.mkv', '.webm'}

TAGS = [  # (filename pattern, tag)
    (r'\.PANO\b', 'pano'), (r'\.NIGHT\b', 'night'), (r'\.PORTRAIT\b', 'portrait'),
    (r'LONG_EXPOSURE', 'long-exposure'), (r'\.RAW-\d+\.', 'raw'),
    (r'^Screenshot', 'screenshot'), (r'^FB_IMG', 'facebook'), (r'-edit-|-edited|_edit', 'edit'), (r'\.MP(~\d+)?$', 'motion'),
]


def exif_dates(paths):
    """Map each image path with DateTimeOriginal to local wall time."""
    out = {}
    paths = [p for p in paths if os.path.splitext(p)[1].lower() in IMG_EXT]
    for i in range(0, len(paths), 200):
        chunk = paths[i:i + 200]
        r = subprocess.run(['exiv2', '-q', '-K', 'Exif.Photo.DateTimeOriginal', '-Pv', *chunk],
                           capture_output=True, text=True, check=False)
        for line in r.stdout.splitlines():
            if len(chunk) == 1:
                p, v = chunk[0], line.strip()
            else:
                m = re.match(r'^(.*\S)\s{2,}(\d{4}:\d\d:\d\d \d\d:\d\d:\d\d)\s*$', line)
                if not m:
                    continue
                p, v = m.group(1), m.group(2)
            try:
                dt = datetime.strptime(v.strip()[:19], '%Y:%m:%d %H:%M:%S')
                out[p] = dt
            except ValueError:
                pass
    return out


def utc_to_local(dt):
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=UTC)
    return dt.astimezone().replace(tzinfo=None)


def name_date(fname):
    m = re.search(r'PXL_(\d{8})_(\d{6})', fname)
    if m:
        return utc_to_local(datetime.strptime(m.group(1) + m.group(2), '%Y%m%d%H%M%S')), 'PXL (UTC)'
    m = re.search(r'(?<!\d)(20\d\d)-(\d\d)-(\d\d)T(\d\d)_(\d\d)_(\d\d)', fname)
    if m:
        return datetime(*map(int, m.groups())), 'name'
    m = re.search(r'(?<!\d)(20\d{6})[_-](\d{6})\d{0,3}(?!\d)', fname)
    if m:
        return datetime.strptime(m.group(1) + m.group(2), '%Y%m%d%H%M%S'), 'name'
    m = re.search(r'(?<!\d)(20\d\d)_(\d\d)_(\d\d)_(\d\d)_(\d\d)_(\d\d)(?!\d)', fname)
    if m:
        return datetime(*map(int, m.groups())), 'name'
    m = re.search(r'(?<!\d)(20\d\d)-(\d\d)-(\d\d)[ _](\d\d)[-.](\d\d)[-.](\d\d)', fname)
    if m:
        return datetime(*map(int, m.groups())), 'name'
    m = re.search(r'FB_IMG_(1\d{12})', fname)
    if m:
        return utc_to_local(datetime.fromtimestamp(int(m.group(1)) / 1000, UTC)), 'FB'
    return None, None


def video_date(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format_tags=creation_time',
                        '-of', 'default=nw=1:nk=1', path], capture_output=True, text=True, check=False)
    v = r.stdout.strip()
    if v and not v.startswith('1970'):
        try:
            return utc_to_local(datetime.fromisoformat(v))
        except ValueError:
            return None
    return None


def duration(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                        '-of', 'default=nw=1:nk=1', path], capture_output=True, text=True, check=False)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 0.0


def takeout_json_date(path):
    d, f = os.path.split(path)
    for cand in os.listdir(d):
        if cand.startswith(f[:46]) and cand.endswith('.json'):
            try:
                with open(os.path.join(d, cand)) as stream:
                    j = json.load(stream)
                ts = int(j['photoTakenTime']['timestamp'])
                return utc_to_local(datetime.fromtimestamp(ts, UTC))
            except (OSError, KeyError, TypeError, ValueError, OverflowError):
                pass
    return None


def tag_for(fname):
    for rx, tag in TAGS:
        if re.search(rx, fname):
            return tag
    return ''


def ext_for(fname):
    e = os.path.splitext(fname)[1].lower()
    if re.fullmatch(r'\.mp(~\d+)?', e):   # Exported motion photo
        return '.mp4'
    return '.jpg' if e == '.jpeg' else e


def shot_time(path, exif):
    f = os.path.basename(path)
    if path in exif:
        return exif[path], 'EXIF'
    dt, how = name_date(f)
    if dt:
        return dt, how
    if os.path.splitext(f)[1].lower() in VID_EXT:
        dt = video_date(path)
        if dt:
            return dt, 'video'
    if '/Takeout/' in path:
        dt = takeout_json_date(path)
        if dt:
            return dt, 'Takeout JSON'
    return datetime.fromtimestamp(os.path.getmtime(path)), 'mtime'


def stem(dt, tag=''):
    s = dt.strftime('%Y-%m-%d_%H-%M-%S')
    return s + ('_' + tag if tag else '')


def digest(path):
    with open(path, 'rb') as stream:
        return hashlib.file_digest(stream, lambda: hashlib.blake2b(digest_size=20)).hexdigest()
