"""Small helpers shared by the two scheduled checks."""
import json
import os
import subprocess
import tempfile
import tomllib
from collections import Counter
from pathlib import Path

SKIP_FILES = {'00-readme.md', '.spola-root', '.directory'}


def settings():
    path = Path(__file__).resolve().parents[1] / 'policies/home-check.toml'
    return tomllib.loads(path.read_text()) if path.exists() else {}


def notify(title, body):
    # An AppImage shell may inject its own incompatible libnotify.
    env = os.environ.copy()
    env.pop('LD_LIBRARY_PATH', None)
    subprocess.run(['notify-send', '--app-name=Home', '--', title, body],
                   env=env, check=True, timeout=15)


def report_changes(current):
    """First run records a baseline. Commit the snapshot only after delivery."""
    state = Path.home() / '.local/state/home-organization'
    state.mkdir(mode=0o700, parents=True, exist_ok=True)
    path = state / 'findings.json'
    new = set()
    if path.exists():
        previous = json.loads(path.read_text())
        new = current - {tuple(row) for row in previous}
    if new:
        counts = Counter(title for title, _ in sorted(new))
        summary = '\n'.join(f'{n} × {title}' for title, n in counts.most_common(3))
        notify(f'home-check (+{len(new)})', summary + '\n~/.local/bin/home-check --quiet')
    with tempfile.NamedTemporaryFile(mode='w', dir=state, delete=False) as tmp:
        json.dump(sorted(current), tmp)
    os.replace(tmp.name, path)
    return len(new)
